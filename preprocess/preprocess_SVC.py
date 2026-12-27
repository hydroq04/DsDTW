# -*- coding:utf-8 -*-
"""
Convert the raw SVC2004 Task 2 signatures (stylus) to the pickle format read by dataset/*.py:

    {user id (int): {True: [genuine, ...], False: [skilled forgery, ...]}}

where each signature is a float64 array of shape (T, 3) with columns x, y, pressure, sampled at 100 Hz.
Filtering, the 12 time functions and z-score normalization are NOT done here: featExt (dataset/utils.py)
does them when the pickle is loaded.

Input (unzip Task2.zip):  <data-dir>/raw/SVC2004_Task2/Task2/U1S1.TXT ...
Output:                   <data-dir>/SVC2004_Task2.pkl, load with finger_scene=False

Usage (from the repo root): python preprocess/preprocess_SVC.py [--data-dir ../Data]
"""
import argparse
import os
import pickle
import numpy

FS = 100. # Hz, sampling rate used in the paper
MAX_PENUP = 10 # points


def joinStrokes(strokes):
    ''' The pen is not recorded while it is lifted, there is only a gap in the timestamps. Each gap is filled
    with a straight line of zero pressure, of at most MAX_PENUP points.
    The paper does not describe this step; among the variants tried, this one is the closest to the SVC
    distances published by the authors in log/seed111/svc.
    `strokes` is a list of (t, sig). Same function as in preprocess_MOBISIG.py.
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


def loadSVC(path):
    ''' Columns: x, y, timestamp, button, azimuth, altitude, pressure. The first line is the number of points.
    The tablet already samples at 100 Hz, so the recorded points are kept as they are.
    '''
    data = numpy.loadtxt(path, skiprows=1)
    t = data[:, 2]
    # Strokes are split on time gaps: the button column is wrong in some files (e.g. U26S11).
    starts = numpy.where(numpy.diff(t) > 1.5 * 1000. / FS)[0] + 1
    return joinStrokes(list(zip(numpy.split(t, starts), numpy.split(data[:, [0, 1, 6]], starts))))


def buildSVC(root):
    ''' 40 users; signatures 1-20 are genuine, 21-40 are skilled forgeries. '''
    sigDict = {}
    for u in range(1, 41):
        load = lambda s: loadSVC(os.path.join(root, "U%dS%d.TXT" % (u, s)))
        sigDict[u] = {True: [load(s) for s in range(1, 21)], False: [load(s) for s in range(21, 41)]}
    return sigDict


def save(sigDict, path):
    lens = [len(s) for user in sigDict.values() for sigs in user.values() for s in sigs]
    with open(path, "wb") as f:
        pickle.dump(sigDict, f, protocol=4)
    print("%s: %d users, %d signatures, length min/median/max = %d/%d/%d"
          % (path, len(sigDict), len(lens), min(lens), numpy.median(lens), max(lens)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Preprocess SVC2004 Task 2')
    parser.add_argument('--data-dir', type=str, default="../Data", help='folder that contains raw/')
    args = parser.parse_args()

    save(buildSVC(os.path.join(args.data_dir, "raw", "SVC2004_Task2", "Task2")),
         os.path.join(args.data_dir, "SVC2004_Task2.pkl"))
