import xmltodict

def scale_sequence(input_file, output_file, scale_factor=1.094118):
    # Read the .xsq file
    with open(input_file, 'r') as f:
        data = xmltodict.parse(f.read())

    # Scale sequence length
    seq_length = int(data['xsequence']['sequenceLength'])
    data['xsequence']['sequenceLength'] = str(int(seq_length * scale_factor))

    # Scale all effect start times and durations
    for model in data['xsequence'].get('models', []):
        for layer in model.get('layers', [{}]):
            for effect in layer.get('effects', {}).get('effect', []):
                if isinstance(effect, dict):
                    start = int(effect.get('@startTime', 0))
                    duration = int(effect.get('@duration', 0))
                    effect['@startTime'] = str(int(start * scale_factor))
                    effect['@duration'] = str(int(duration * scale_factor))

    # Write to output file
    with open(output_file, 'w') as f:
        f.write(xmltodict.unparse(data, pretty=True))

# Usage: Adjust paths to your xLights show folder
scale_sequence('Sequence_85BPM.xsq', 'Sequence_Scaled_85BPM.xsq', scale_factor=1.094118)