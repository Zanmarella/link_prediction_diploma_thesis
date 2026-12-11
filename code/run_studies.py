"""Extended studies with registered settings, paired splits and saved runs."""
import argparse
import hashlib
import json
import platform
from pathlib import Path
import numpy as np
import sklearn
import torch
from data import generate
from experiment import fit, write_csv
from study_data import load_email, retained_training


def run_studies(root, baseline, settings):
    root = Path(root)
    out = root / 'results/extended'
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(baseline['threads'])
    torch.use_deterministic_algorithms(True)
    rows, curves = [], []
    jobs = [('feature_noise', x) for x in settings['feature_noise_values']]
    jobs += [('training_retention', x) for x in settings['training_retention_values']]
    jobs += [('email_eu_core', 1.0)]
    for study, value in jobs:
        for seed in settings['seeds']:
            config = dict(baseline, models=settings['models'], evaluate_direction=True)
            if study == 'feature_noise':
                config['feature_noise'] = value
                data = generate(config, seed, settings['synthetic_rho'])
            elif study == 'training_retention':
                data = retained_training(config, seed, settings['synthetic_rho'], value)
            else:
                data = load_email(root, seed)
                config.update(feature_dim=data.features.shape[1], max_epochs=settings['real_max_epochs'],
                              patience=settings['real_patience'], batch_size=settings['real_batch_size'],
                              learning_rate=settings['real_learning_rate'], sparse_operators=True)
            for mode in settings['models']:
                result, history = fit(config, data, seed, mode)
                rows.append(dict(study=study, setting=value, **result))
                curves.extend(dict(study=study, setting=value, seed=seed, model=mode, **r) for r in history)
                print(f"{study}={value:g} seed={seed} {mode}: AUC={result['test_auc']:.4f} "
                      f"AP={result['test_ap']:.4f} direction={result['direction_accuracy']:.4f}", flush=True)
                write_csv(out / 'runs.csv', rows)
                write_csv(out / 'learning_curves.csv', curves)
    metrics = ['test_auc', 'test_ap', 'direction_accuracy', 'train_bce', 'validation_bce', 'test_bce', 'train_objective']
    summary, paired = [], []
    for study, value in jobs:
        for mode in settings['models']:
            group = [r for r in rows if r['study']==study and r['setting']==value and r['model']==mode]
            record = dict(study=study, setting=value, model=mode, n=len(group), parameters=group[0]['parameters'])
            for metric in metrics:
                record[metric+'_mean'] = float(np.mean([r[metric] for r in group]))
                record[metric+'_std'] = float(np.std([r[metric] for r in group], ddof=1))
            summary.append(record)
        for model in ['Dir', 'DirUnion']:
            for metric in ['test_auc', 'test_ap', 'direction_accuracy']:
                differences = []
                for seed in settings['seeds']:
                    bymodel = {r['model']:r for r in rows if r['study']==study and r['setting']==value and r['seed']==seed}
                    differences.append(bymodel[model][metric]-bymodel['SymWide'][metric])
                paired.append(dict(study=study, setting=value, model=model, control='SymWide', metric=metric,
                                   mean=float(np.mean(differences)), std=float(np.std(differences, ddof=1))))
    write_csv(out/'summary.csv', summary)
    write_csv(out/'paired_differences.csv', paired)
    metadata = dict(baseline_config=baseline, study_config=settings, python=platform.python_version(),
                    platform=platform.platform(), numpy=np.__version__, torch=torch.__version__, sklearn=sklearn.__version__,
                    source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in sorted(Path(__file__).parent.glob('*.py'))})
    (out/'metadata.json').write_text(json.dumps(metadata, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    run_studies(args.root, json.loads((args.root/'code/configs/baseline.json').read_text()),
                json.loads((args.root/'code/configs/studies.json').read_text()))
