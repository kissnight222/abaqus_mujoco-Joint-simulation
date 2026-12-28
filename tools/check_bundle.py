"""Read-only checks for source, sample results, and standalone MuJoCo replay."""
import ast
import gzip
import hashlib
import importlib.util
import os
from pathlib import Path

import mujoco
import numpy as np

root = Path(__file__).resolve().parents[1]
for path in root.rglob('*.py'):
    ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
for path in root.rglob('*.csv.gz'):
    with gzip.open(path, 'rb') as fp:
        assert fp.readline().strip(), path
        while fp.read(1024 * 1024):
            pass
manifest = root / 'MANIFEST.sha256'
if manifest.exists():
    for line in manifest.read_text().splitlines():
        digest, name = line.split('  ', 1)
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name

path = root / 'solid_leg_5k' / 'foot_corrected.xml'
for mode, scale in [('pd', 1.0), ('soft', 0.35)]:
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)
    mujoco.mj_resetDataKeyframe(model, data, 0)
    q0 = data.qpos[1:].copy()
    kp = scale * np.array([160, 120, 60])
    kd = np.sqrt(scale) * np.array([5, 4, 1.6])
    result = np.empty((20000, 8))
    for i in range(20000):
        if i % 100 == 0:
            data.qfrc_applied[1:] = np.clip(
                kp * (q0 - data.qpos[1:]) - kd * data.qvel[1:],
                [-40, -40, -20], [40, 40, 20])
        mujoco.mj_step(model, data)
        result[i] = [data.qfrc_constraint[0], -1000 * data.qpos[0],
                     data.qvel[0], *data.qfrc_applied[2:],
                     sum(data.qvel[1:]), *data.qpos[2:]]
    expected = np.load(root / 'solid_leg_5k' / ('final_' + mode + '.npy'))
    error = float(np.max(np.abs(result - expected)))
    print(mode, 'maximum replay difference', error)
    assert np.allclose(result, expected, rtol=1e-6, atol=1e-6)
print('Source parsing, gzip integrity, manifest and standalone replay passed.')
