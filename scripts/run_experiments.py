#!/usr/bin/env python3
import argparse, yaml, random, csv, time, tempfile
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--seed', type=int, default=None)
    p.add_argument('--reps', type=int, default=None)
    p.add_argument('--outdir', type=str, default='data/logs')
    p.add_argument('--config', type=str, default='config/config.yaml')
    args = p.parse_args()

    with open(args.config, 'r') as f:
        cfg = yaml.safe_load(f)

    reps = args.reps if args.reps is not None else cfg['simulation']['reps']
    if reps <= 0:
        p.error('--reps must be positive')
    seed = args.seed if args.seed is not None else cfg['simulation'].get('seed')
    rng = random.Random(seed)
    dist = cfg['distributions']
    workloads = cfg['workloads']
    policies  = cfg['policies']

    Path(args.outdir).mkdir(parents=True, exist_ok=True)
    ts = int(time.time())
    # A unique file keeps concurrent/repeated runs from overwriting data.
    temp_csv = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', newline='', encoding='utf-8',
                                         dir=args.outdir, prefix=f'logs_{ts}_',
                                         suffix='.tmp', delete=False) as f:
            temp_csv = Path(f.name)
            w = csv.writer(f)
            w.writerow(['timestamp','workload','policy','energy_mj','latency_ms','frame_drop','jitter_ms'])
            for wl in workloads:
                for pol in policies:
                    for _ in range(reps):
                        e_lo, e_hi = dist[wl]['energy_mj'][pol]
                        l_lo, l_hi = dist[wl]['latency_ms'][pol]
                        energy = rng.uniform(e_lo, e_hi)
                        latency = rng.uniform(l_lo, l_hi)
                        frame = ''
                        jitter = ''
                        if wl == 'arvr':
                            fd_lo, fd_hi = dist[wl]['frame_drop'][pol]
                            jt_lo, jt_hi = dist[wl]['jitter_ms'][pol]
                            frame = rng.uniform(fd_lo, fd_hi)
                            jitter = rng.uniform(jt_lo, jt_hi)
                        w.writerow([ts, wl, pol, f'{energy:.2f}', f'{latency:.2f}', f'{frame}', f'{jitter}'])
        # Publish only complete logs; aggregation ignores the temporary file.
        out_csv = temp_csv.with_suffix('.csv')
        out_csv.hardlink_to(temp_csv)
    finally:
        if temp_csv is not None:
            temp_csv.unlink(missing_ok=True)

    print(out_csv)

if __name__ == '__main__':
    main()
