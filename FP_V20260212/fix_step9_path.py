import json

nb_path = r"e:\fiberphotometry\data\Projects\doric_fiberphotometry\FP_V20260212\FP_steps.ipynb"

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

changed = False
for cell in nb['cells']:
    source = "".join(cell.get('source', []))
    if "EVENTS_PATH = './classified_events_df.csv'" in source:
        print("Found target line in Step 9.")
        new_source = []
        for line in cell['source']:
            if "EVENTS_PATH = './classified_events_df.csv'" in line:
                new_line = line.replace("./classified_events_df.csv", "./results/classified_events_df.csv")
                new_source.append(new_line)
                print(f"Replaced: {line.strip()} -> {new_line.strip()}")
            else:
                new_source.append(line)
        cell['source'] = new_source
        changed = True

if changed:
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1)
    print("Notebook updated successfully.")
else:
    print("Target line not found.")
