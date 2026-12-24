/*
 * Compare existing SAMURAI/ichorCNA outputs by patient.
 */

params.input_dir = null
params.sample_sheet = null
params.bin_size_bp = null
params.outdir = 'comparison_results'

// Stage imported Python modules as explicit inputs so edits invalidate dependent tasks.
process READ_SAMPLE_SHEET {
    input:
    path sample_sheet, stageAs: 'longitudinal_samples.tsv'
    path validator_script
    path input_reader

    output:
    path 'samples.json'

    script:
    // An empty file list selects the built-in pilot samples.
    def samples = sample_sheet ? '--sample-sheet longitudinal_samples.tsv' : ''
    """
    python3 '${validator_script}' --list-samples ${samples} > samples.json
    """
}

process VALIDATE_CNA_INPUTS {
    tag "$patient"
    publishDir "${params.outdir}/validation/per_patient", mode: 'copy',
        saveAs: { "${patient}.validation.json" }

    input:
    tuple val(patient), path(tables, stageAs: 'ichorcna/*'), val(samples_json)
    path validator_script
    path input_reader
    val bin_size_bp

    output:
    tuple val(patient), path('validation.json')

    script:
    def width = bin_size_bp ? "--bin-size-bp '${bin_size_bp}'" : ''
    """
    python3 '${validator_script}' --input-dir ichorcna --validated-samples-stdin ${width} --validation-report validation.json <<'SAMPLES_JSON'
    ${samples_json}
    SAMPLES_JSON
    """
}

process MERGE_VALIDATION_REPORTS {
    publishDir "${params.outdir}/validation", mode: 'copy',
        saveAs: { 'cohort.validation.json' }

    input:
    // Each patient produces validation.json. Give the staged copies distinct names.
    path reports, stageAs: 'reports/validation??.json'
    path validator_script
    path input_reader

    output:
    path 'validation.json'

    script:
    """
    python3 '${validator_script}' --merge-validation-reports reports/*.json --validation-report validation.json
    """
}

process COMPARE_LONGITUDINAL_SEGMENTS {
    tag "$patient"
    publishDir params.outdir, mode: 'copy'

    input:
    tuple val(patient), path(validation_report), path(tables, stageAs: 'ichorcna/*')
    path comparison_script
    path validator_script
    path input_reader

    output:
    path '*.harmonized_intervals.tsv'

    script:
    """
    python3 '${comparison_script}' --input-dir ichorcna --validated-report '${validation_report}' --output-dir .
    """
}

workflow {
    if (!params.input_dir) {
        error 'Provide --input_dir with the directory containing the ichorCNA tables.'
    }
    if (params.bin_size_bp != null && !(params.bin_size_bp.toString() ==~ /[1-9][0-9]*/)) {
        error '--bin_size_bp must be a positive integer.'
    }

    def comparison = channel.value(file("${projectDir}/scripts/compare_longitudinal_segments.py"))
    def validator = channel.value(file("${projectDir}/scripts/validate_longitudinal_inputs.py"))
    def reader = channel.value(file("${projectDir}/scripts/ichorcna_inputs.py"))
    def width = channel.value(params.bin_size_bp == null ? '' : params.bin_size_bp.toString())
    def sheet = channel.value(params.sample_sheet ? [file(params.sample_sheet, glob: false, checkIfExists: true)] : [])

    def sample_rows = READ_SAMPLE_SHEET(sheet, validator, reader)
    // Group in sheet order so each patient retains the requested time-point order.
    def patients = sample_rows.flatMap { rows ->
        def samples_by_patient = new groovy.json.JsonSlurper().parseText(rows.text).groupBy { it.patient_id }
        samples_by_patient.collect { patient, samples ->
            def tables = samples.collectMany { sample ->
                [
                    file("${params.input_dir}/${sample.sample_id}.seg.txt", glob: false, checkIfExists: true),
                    file("${params.input_dir}/${sample.sample_id}.cna.seg", glob: false, checkIfExists: true)
                ]
            }
            // Pass only this patient's rows so adding a patient can reuse earlier validations.
            tuple(patient, tables, groovy.json.JsonOutput.toJson(samples))
        }
    }

    def validated = VALIDATE_CNA_INPUTS(patients, validator, reader, width)
    def all_reports = validated.map { patient, report -> report }.collect(sort: true)
    def cohort_report = MERGE_VALIDATION_REPORTS(all_reports, validator, reader)

    // Check the cohort's bin width before comparing, while keeping the combined report out of patient task inputs.
    def patient_inputs = validated.join(patients.map { patient, tables, samples_json -> tuple(patient, tables) })
        .combine(cohort_report)
        .map { patient, report, tables, summary -> tuple(patient, report, tables) }
    COMPARE_LONGITUDINAL_SEGMENTS(patient_inputs, comparison, validator, reader)
}
