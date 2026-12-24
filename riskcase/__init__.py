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
ai_review   builds the AI oversight review
summary     builds the one-page summary
pages       second test: fake web pages, page rules, and the page reader
follow_up   runs the second test and saves the results
figures     draws the charts for the documentation
"""
