filename = r'e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb'

targets = [
    "state['isos_filtered'] = state['isos_down'].copy()",
    "g_in = state['grabda_down']"
]

print(f"Scanning {filename} for patched code...")

with open(filename, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f, 1):
        for target in targets:
            if target in line:
                print(f"VERIFIED '{target}' at line {i}")
