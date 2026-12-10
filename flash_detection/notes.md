# PARAMETERS
## 01. Experiment's structure

## 02. Stimuli

## 03. Independent variable: Tone Timing and Pitch

## 04. Control variables


## 05. Variables to save
- difference between standard and deviant for timing deviants
- difference between standard and deviant for frequency deviants

The choice of parameters is guided by simulating experimental session and chosing the ones where the distribution of frequency and timing deviants does not show any obvious patterns or correlations, to ensure no confounding effects.

# MRI
### VARY ACROSS TRIALS & EXP. SESSIONS
ITI is randomly sampled in len(no_trials) on each experimental session.

### CONSTANT OVER TRIALS & VARY ACROSS EXP. SESSIONS
ISI if min & max are NOT the same value in params
NO_TONES if min & max are NOT the same value in params

### CONSTANT OVER TRIALS & CONSTANT ACROSS EXP. SESSIONS
ISI if min & max are the same value in params
NO_TONES if min & max are the same value in params