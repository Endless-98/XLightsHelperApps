import xmltodict

def scale_sequence(input_file, output_file, scale_factor=1.094118):
    # Read the .xsq file
    with open(input_file, 'r') as f:
        data = xmltodict.parse(f.read())

    # Scale sequence duration (convert seconds to milliseconds for consistency)
    seq_duration = float(data['xsequence']['head']['sequenceDuration']) * 1000  # Convert to ms
    data['xsequence']['head']['sequenceDuration'] = str(float(seq_duration * scale_factor) / 1000)  # Back to seconds

    # Counter for modified effects
    num_effects_modified = 0

    # Scale effects under ElementEffects
    element_effects = data['xsequence'].get('ElementEffects', {})
    for element in element_effects.get('Element', []):
        effect_layers = element.get('EffectLayer')
        if effect_layers is not None:  # Check if EffectLayer exists
            if isinstance(effect_layers, list):
                for layer in effect_layers:
                    if isinstance(layer, dict):
                        effects = layer.get('Effect', [])
                        for effect in effects:
                            if isinstance(effect, dict):
                                start = float(effect.get('@startTime', 0))
                                end = float(effect.get('@endTime', 0))
                                effect['@startTime'] = str(float(start * scale_factor))
                                effect['@endTime'] = str(float(end * scale_factor))
                                num_effects_modified += 1
            elif isinstance(effect_layers, dict):  # Handle single EffectLayer
                effects = effect_layers.get('Effect', [])
                for effect in effects:
                    if isinstance(effect, dict):
                        start = float(effect.get('@startTime', 0))
                        end = float(effect.get('@endTime', 0))
                        effect['@startTime'] = str(float(start * scale_factor))
                        effect['@endTime'] = str(float(end * scale_factor))
                        num_effects_modified += 1

    # Print tally of modified effects
    print(f'Number of effects modified: {num_effects_modified}')

    # Write to output file
    with open(output_file, 'w') as f:
        f.write(xmltodict.unparse(data, pretty=True))

# Usage: Adjust paths to your xLights show folder
scale_sequence('Even Better Christmas.xsq', 'Even Better Christmas - Scaled.xsq', scale_factor=1.094118)