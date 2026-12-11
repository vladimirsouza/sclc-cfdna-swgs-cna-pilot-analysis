/*
 * Compare existing SAMURAI/ichorCNA outputs by patient.
 */
nextflow.enable.dsl = 2

params.input_dir = null
params.sample_sheet = null
params.bin_size_bp = null
params.validate_inputs = true
params.outdir = 'comparison_results'

process VALIDATE_CNA_INPUTS {
    publishDir params.outdir, mode: 'copy'

    input:
    path tables, stageAs: 'ichorcna/*'
    path sample_sheet, stageAs: 'longitudinal_samples.tsv'
    path comparison_script
    val bin_size_bp

    output:
    path 'validation.json'

    script:
    def samples = sample_sheet ? "--sample-sheet '${sample_sheet[0]}'" : ''
    def width = bin_size_bp ? "--bin-size-bp '${bin_size_bp}'" : ''
    """
    python3 '${comparison_script}' --input-dir ichorcna ${samples} ${width} --validation-report validation.json
    """
}

process COMPARE_LONGITUDINAL_SEGMENTS {
    publishDir params.outdir, mode: 'copy'

    input:
    path tables, stageAs: 'ichorcna/*'
    path sample_sheet, stageAs: 'longitudinal_samples.tsv'
    path comparison_script
    val bin_size_bp
    path validation_report

    output:
    path '*.harmonized_intervals.tsv'

    script:
    def samples = sample_sheet ? "--sample-sheet '${sample_sheet[0]}'" : ''
    def width = bin_size_bp ? "--bin-size-bp '${bin_size_bp}'" : ''
    """
    python3 '${comparison_script}' --input-dir ichorcna ${samples} ${width} --output-dir .
    """
}

workflow {
    if (!params.input_dir) {
        error 'Provide --input_dir with the directory containing the ichorCNA tables.'
    }
    def validate = params.validate_inputs.toString()
    if (!(validate in ['true', 'false'])) {
        error '--validate_inputs must be true or false.'
    }
    if (params.bin_size_bp != null && !(params.bin_size_bp.toString() ==~ /[1-9][0-9]*/)) {
        error '--bin_size_bp must be a positive integer.'
    }

    def tables = channel.fromPath(
        ["${params.input_dir}/*.seg.txt", "${params.input_dir}/*.cna.seg"],
        checkIfExists: true
    ).collect(sort: true)
    def sheet = channel.value(params.sample_sheet ? [file(params.sample_sheet, checkIfExists: true)] : [])
    def script_file = channel.value(file("${projectDir}/scripts/compare_longitudinal_segments.py"))
    def width = channel.value(params.bin_size_bp == null ? '' : params.bin_size_bp.toString())
    def report = channel.value([])
    if (validate == 'true') {
        report = VALIDATE_CNA_INPUTS(tables, sheet, script_file, width)
    }
    COMPARE_LONGITUDINAL_SEGMENTS(tables, sheet, script_file, width, report)
}
