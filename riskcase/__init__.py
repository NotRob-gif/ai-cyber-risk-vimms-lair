"""Code for the Vimm's Lair cyber risk case study.

settings    every number that shapes the experiment
simulate    makes the synthetic monitoring records
signals     turns a raw record into the signals both detectors read
rules       the rule-based detector
model       the Isolation Forest detector
evaluate    scores the detectors
experiment  runs the whole experiment and saves the results
risk        NIST SP 800-30 risk scoring for the risk register
report      builds the exportable assessment report
"""
