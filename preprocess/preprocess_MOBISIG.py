# -*- coding:utf-8 -*-
"""
Convert the raw MOBISIG signatures (finger) to the pickle format read by dataset/*.py:

    {user id (int): {True: [genuine, ...], False: [skilled forgery, ...]}}

where each signature is a float64 array of shape (T, 3) with columns x, y, pressure, sampled at 100 Hz.
Filtering, the 12 time functions and z-score normalization are NOT done here: featExt (dataset/utils.py)
does them when the pickle is loaded.

Input (unzip MOBISIG.ZIP):  <data-dir>/raw/MOBISIG/USER1/SIGN_GEN_USER1_USER1_1.csv ...
Output:                     <data-dir>/MOBISIG_finger.pkl, load with finger_scene=True

Usage (from the repo root): python preprocess/preprocess_MOBISIG.py [--data-dir ../Data]
"""
import argparse
import os
import pickle
import numpy
from scipy.interpolate import PchipInterpolator

FS = 100. # Hz, sampling rate used in the paper
MAX_PENUP = 10 # points


def resampleStroke(t, sig):
    ''' Resample one stroke to FS. `t` is in ms and non-decreasing. '''
    keep = numpy.append(numpy.diff(t) > 0, True) # repeated timestamps: keep the last point
    t = t[keep]; sig = sig[keep]
    if len(t) == 1:
        return t, sig
    # Shape-preserving cubic: a plain cubic spline overshoots where the finger pauses.
    grid = numpy.arange(t[0], t[-1] + 1e-6, 1000. / FS)
    return grid, PchipInterpolator(t, sig)(grid)


def joinStrokes(strokes):
    ''' The finger is not recorded while it is lifted, there is only a gap in the timestamps (up to 28 s).
    Each gap is filled with a straight line of zero pressure, of at most MAX_PENUP points.
    The paper does not describe this step; the rule was chosen on SVC2004 Task 2, where it is the closest to
    the distances published by the authors. They published none for MOBISIG.
    `strokes` is a list of (t, sig). Same function as in preprocess_SVC.py.
    '''
    out = [strokes[0][1]]
    for (t0, s0), (t1, s1) in zip(strokes[:-1], strokes[1:]):
        n = min(int(round((t1[0] - t0[-1]) * FS / 1000.)) - 1, MAX_PENUP)
        if n > 0:
            w = numpy.arange(1, n + 1)[:, None] / (n + 1.)
            line = (1 - w) * s0[-1] + w * s1[0]
            line[:, 2] = 0
            out.append(line)
        out.append(s1)
    return numpy.concatenate(out, axis=0)


def loadMOBISIG(path):
    ''' Columns: x, y, timestamp, pressure, fingerarea, velocityx, velocityy, ... (about 60 Hz). '''
    data = numpy.loadtxt(path, delimiter=',', skiprows=1)
    t = data[:, 2]
    sig = data[:, [0, 1, 3]]
    sig[:, 1] *= -1 # the y axis of the screen points down, that of the tablet points up
    starts = numpy.where((data[:, 5] == 0) & (data[:, 6] == 0))[0] # velocity is reset to (0, 0) at finger-down
    starts = starts[starts > 0]
    sig = joinStrokes([resampleStroke(*s) for s in zip(numpy.split(t, starts), numpy.split(sig, starts))])
    sig[:, 2] /= numpy.max(sig[:, 2]) # finger scenario: maximal pressure is 1.0 (Sec. V-A of the paper)
    return sig


def buildMOBISIG(root):
    ''' 83 users. Signatures are ordered by their number, i.e. by session: genuine 1-15, 16-30, 31-45. '''
    sigDict = {}
    for u in range(1, 84):
        folder = os.path.join(root, "USER%d" % u)
        files = {"GEN": {}, "FOR": {}}
        for name in os.listdir(folder): # SIGN_[GEN|FOR]_USER[owner]_USER[writer]_[number].csv
            _, kind, _, _, number = os.path.splitext(name)[0].split("_")
            files[kind][int(number)] = os.path.join(folder, name)
        assert len(files["GEN"]) == 45 and len(files["FOR"]) == 20, folder
        sigDict[u] = {True: [loadMOBISIG(files["GEN"][n]) for n in sorted(files["GEN"])],
                      False: [loadMOBISIG(files["FOR"][n]) for n in sorted(files["FOR"])]}
    return sigDict


def save(sigDict, path):
    lens = [len(s) for user in sigDict.values() for sigs in user.values() for s in sigs]
    with open(path, "wb") as f:
        pickle.dump(sigDict, f, protocol=4)
    print("%s: %d users, %d signatures, length min/median/max = %d/%d/%d"
          % (path, len(sigDict), len(lens), min(lens), numpy.median(lens), max(lens)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Preprocess MOBISIG')
    parser.add_argument('--data-dir', type=str, default="../Data", help='folder that contains raw/')
    args = parser.parse_args()

    save(buildMOBISIG(os.path.join(args.data_dir, "raw", "MOBISIG")),
         os.path.join(args.data_dir, "MOBISIG_finger.pkl"))
