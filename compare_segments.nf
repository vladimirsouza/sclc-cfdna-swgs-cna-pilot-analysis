/*
 * Compare existing SAMURAI/ichorCNA outputs by patient.
 */
nextflow.enable.dsl = 2

params.input_dir = null
params.sample_sheet = null
params.bin_size_bp = null
params.outdir = 'comparison_results'

process VALIDATE_CNA_INPUTS {
    publishDir params.outdir, mode: 'copy'

    input:
    path tables, stageAs: 'ichorcna/*'
    path sample_sheet, stageAs: 'longitudinal_samples.tsv'
    path validator_script
    path input_reader
    val bin_size_bp

    output:
    path 'validation.json'

    script:
    def samples = sample_sheet ? "--sample-sheet '${sample_sheet[0]}'" : ''
    def width = bin_size_bp ? "--bin-size-bp '${bin_size_bp}'" : ''
    """
    python3 '${validator_script}' --input-dir ichorcna ${samples} ${width} --validation-report validation.json
    """
}

process COMPARE_LONGITUDINAL_SEGMENTS {
    publishDir params.outdir, mode: 'copy'

    input:
    path tables, stageAs: 'ichorcna/*'
    path comparison_script
    path validator_script
    path input_reader
    path validation_report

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

    def tables = channel.fromPath(
        ["${params.input_dir}/*.seg.txt", "${params.input_dir}/*.cna.seg"],
        checkIfExists: true
    ).collect(sort: true)
    def sheet = channel.value(params.sample_sheet ? [file(params.sample_sheet, checkIfExists: true)] : [])
    def comparison = channel.value(file("${projectDir}/scripts/compare_longitudinal_segments.py"))
    def validator = channel.value(file("${projectDir}/scripts/validate_longitudinal_inputs.py"))
    def reader = channel.value(file("${projectDir}/scripts/ichorcna_inputs.py"))
    def width = channel.value(params.bin_size_bp == null ? '' : params.bin_size_bp.toString())
    def report = VALIDATE_CNA_INPUTS(tables, sheet, validator, reader, width)
    COMPARE_LONGITUDINAL_SEGMENTS(tables, comparison, validator, reader, report)
}
