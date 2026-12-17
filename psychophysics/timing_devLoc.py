#! /usr/bin/env python
# Time-stamp: <16-12-2026; m.utrosa@bcbl.eu>
'''
Testing detection accuracy (sensitivity) for timing deviant tones 
TODO: check sound gen if it's correct because the main task implements it differently (check timing of events)
TODO: add instructions from ERF
TODO: create 3 versions (3 languages)

Monitor resolution in Behavioral Cabin 2, in KORTA: 1920x1080
Pitch and timing variables correspond to parameter settings in 
config_timfreq.py (main task) as of 16th December 2026.
'''
#1: INSTALL LIBRARIES
import random
import numpy as np
import sounddevice as sd
from datetime import datetime 
from expyriment import design, control, stimuli, misc, io

# Import the external sequence generation file
import stimuli_generation as sg

#2: SET MODE and OUTPUT DEVICE
control.set_develop_mode(on = True) # Set to False when running the real experiment

#3: DEFINE PARAMETERS OF INTEREST
# The deltas define the delay in tone onset timing that is above threshold
par_interest = {
    "DELTAS_BELOW" : [0, 4, 8, 13], # msec; clearly below threshold
    "DELTAS_MID"   : [19, 27, 36, 40, 48, 57, 63, 69, 74], # msec; around threshold
    "DELTAS_ABOVE" : [80, 100, 125], # msec; clearly above threshold
}

#4: DEFINE BASE UNCHANGING PARAMETERS
par = {

    # Experiment structure 
    "RESPONSE_TIME" : 2000,   # msec (detection & confidence; as fast and accurate as possible)
    "READING_TIME"  : 3000,   # msec (ensuring reading at the start & end of the experiment)
    "REST_TIME"     : 120000, # msec; 2 min (max rest time allowed)
    "N_TRIALS"      : 600,    # in total; 300 signal and 300 no-signal events
    "MAX_BREAK_NO"  : 30,     # max number of times the participant can take a break
    "RESPONSE_KEYS_DELAY" : [
    misc.constants.K_LEFT,  # ASCII: 1073741904
    misc.constants.K_DOWN,  # ASCII: 1073741905
    misc.constants.K_RIGHT, # ASCII: 1073741903
    misc.constants.K_SPACE  # ASCII: 32
    ],
    "RESPONSE_KEYS_CONFIDENCE" : [
    misc.constants.K_1,    # ASCII: 49
    misc.constants.K_2,    # ASCII: 50
    misc.constants.K_3,    # ASCII: 51
    misc.constants.K_4,    # ASCII: 52
    misc.constants.K_SPACE # ASCII: 32
    ],

	# Visual
    "FIXATION_CROSS_SIZE"     : (20, 20),
	"FIXATION_CROSS_POSITION" : (0, 0),
	"FIXATION_CROSS_WIDTH"    : 4,
	"HEADING_SIZE"            : 30, 
	"TEXT_SIZE"               : 20,
    "WHITE"                   : (255, 255, 255), # fixation cross
    "BLACK"                   : (0, 0, 0),       # screen background

	# Timing & pitch settings for audio (like in the main task: config_timfreq.py)
    "ISI"             : 500,    # msec;
    "NO_TONES"        : 4,      # 3 standards to anchor perception & the min. number needed for a melody
                                # as informed by iterative singing preferences: 10.1016/j.cub.2023.02.070
    "DISPLACED_TONE"  : 4,      # The index (1-indexed) of the tone that is displaced in timing. If False,
                                # it's randomly determined, ensuring the first 3 tones aren't displaced.
    "TONE_DURATION"   : 50,     # msec
    "NUM_HARMONICS"   : 10,     # Number of harmonics
    "HARMONIC_FACTOR" : 0.8,    # Harmonic amplitude decay factor
    "MAX_AMPLITUDE"   : 1.14,   # Defined through a simulation
    "SAMPLE_RATE"     : 48000,  # Hz
    "TAU"             : 5,      # Ramping window in msec
    "PIT_DEVS" : [1/600, 1/200, 1/97, 1/55, 1/27, 1/16, 1/11, 1/7, 1/5, 1/4, 1/3], # semitones
    "FREQ_MIN" : 200,  # Hz
    "FREQ_MAX" : 500,  # Hz

    # Text (for instructions and goodbye message)
    "INTRO_HEADING" : f"Welcome to the change detection test",
    "INTRO_TEXT"    : (f"When the experiment starts, you will see a white + symbol in the middle of the screen. "
                        "Please keep looking at it for the entire duration of the task.\n\n"
                        "You will hear a series of tones: "
                        "your task is to pay attention to whether any of the tones is presented at a different timing interval to the rest.\n\n "
                        "If you think you hear a tone that is presented at a different interval, please press any key with the number 1, 2, 3, or 4.\n\n"
                        "Thank you for your attention! \n\n \n\n You may now press the space bar to being."),
    "DELAY_HEADING" : "",
    "DELAY_TEXT"    : " EARLY  ←      ON-TIME  ↓      LATE  →",
    "CONFIDENCE_HEADING" : "",
    "CONFIDENCE_TEXT"    : "1  not sure at all\n\n2  a little sure\n\n3  quite sure\n\n4  completely sure",  
    "REST_HEADING" : "BREAK",
    "REST_TEXT"    : f"Please feel free to rest for max 2 min. You could even step outside for a moment.\n\n "
                      "Once you're ready to continue, put the headphones on and press the spacebar.",
    "END_HEADING"  : "The End of the Experiment", 
    "END_TEXT"     : "Thank you so much for your participation!\n\n",
}

#5: INITIALIZE EXPERMIENT
sesh = input("Enter the session number:")
tone_loudness = input("Enter the desired loudness:") # dB SPL
exp  = design.Experiment(name = "timingDev")
control.initialize(exp)

# Set variables to be saved
exp.add_data_variable_names([
    'SUB_ID',
    'SESSION_NO',
    'BLOCK_NO',
    'TRIAL_NO', 
    'ISI',
    'TONE_FREQ',
    'DELTA',
    'DELTA_ABS',
    'DELAY_RESPONSE',
    'DELAY_RT',
    'CONFIDENCE_RESPONSE',
    'CONFIDENCE_RT'
    ])

# Get current time for unique ID of output files
now = datetime.now() 
ts  = int(now.timestamp()) 

#6: CREATE STIMULI
# Create general experiment features and preload them for faster presentation
keyboard = io.Keyboard()

cross = stimuli.FixCross(
    size       = par["FIXATION_CROSS_SIZE"],
	position   = par["FIXATION_CROSS_POSITION"], 
	line_width = par["FIXATION_CROSS_WIDTH"],
    colour     = par["WHITE"]
)
cross.preload()

instructions = stimuli.TextScreen(
    heading        = par["INTRO_HEADING"],
    heading_size   = par["HEADING_SIZE"],
    heading_colour = par["WHITE"],
    text           = par["INTRO_TEXT"],
    text_size      = par["TEXT_SIZE"],
    text_colour    = par["WHITE"])
instructions.preload()

delay = stimuli.TextScreen(
    heading        = par["DELAY_HEADING"],
    heading_size   = par["HEADING_SIZE"],
    heading_bold   = True,
    heading_colour = par["WHITE"],               
    text           = par["DELAY_TEXT"],
    text_size      = par["TEXT_SIZE"] + 5,
    text_colour    = par["WHITE"])
delay.preload()

confidence = stimuli.TextScreen(
    heading        = par["CONFIDENCE_HEADING"],
    heading_size   = par["HEADING_SIZE"],
    heading_bold   = True,
    heading_colour = par["WHITE"],               
    text           = par["CONFIDENCE_TEXT"],
    text_size      = par["TEXT_SIZE"] + 5,
    text_colour    = par["WHITE"])
confidence.preload()

goodbye_message = stimuli.TextScreen(
    heading        = par["END_HEADING"],
    heading_size   = par["HEADING_SIZE"],
    heading_colour = par["WHITE"],
    text           = par["END_TEXT"],   
    text_colour    = par["WHITE"],
    text_size      = par["TEXT_SIZE"])
goodbye_message.preload()

# Generate a list of signal and no signal trials (deltas)
n_trials = int(par['N_TRIALS'] / 2)
no_signal_trials = par_interest['DELTAS_BELOW'] * int((n_trials / len(par_interest['DELTAS_BELOW'])))
len_above = len(par_interest['DELTAS_MID']) + 1 # 1 corresponds to all DELTAS_ABOVE (considred the same)
mid_trials = par_interest['DELTAS_MID'] * int((n_trials / len_above))
above_trials = par_interest['DELTAS_ABOVE'] * int(((n_trials / len_above) / len(par_interest['DELTAS_ABOVE'])))
signal_trials = mid_trials + above_trials

# Combine and shuffle
trials = no_signal_trials + signal_trials
random.shuffle(trials)
# Define the factors for pitch deviants
PIT_DEV_pos = np.array(par["PIT_DEVS"])
PIT_DEV_neg = -PIT_DEV_pos
PIT_DEV_arr = np.concatenate([PIT_DEV_pos, PIT_DEV_neg])
PIT_DEV     = np.sort(PIT_DEV_arr).tolist()

# Create a list of tone frequencies
TONE_FREQS = []
UNALLOWED_BASE_FREQ = []

# Randomly select an initial standard frequency
fStd = random.choices(
    range(par["FREQ_MIN"], par["FREQ_MAX"] + 1),
    k=1
    )[0]

# Get the smallest and largest pitch deviants of the first fStd
max_pitDev = round(fStd * (2 ** max(PIT_DEV)), 1)
min_pitDev = round(fStd * (2 ** min(PIT_DEV)), 1)

# Add remaining fStds
for _ in range(par["MAX_BREAK_NO"] - 1):
    
    fStd_found = False
    while not fStd_found:

        # Randomly select a new fStd
        fStd = random.choices(
            range(par["FREQ_MIN"], par["FREQ_MAX"] + 1),
            k=1
            )[0]
        
        # Make sure the fStd is the same as in previous blocks
        if fStd not in UNALLOWED_BASE_FREQ:

            # Current fStd should not be deviant of the previous block
            if fStd > max_pitDev or fStd < min_pitDev:
                fStd_found = True
    
    # Get  the smallest and largest pitch deviants of current block
    max_pitDev = round(fStd * (2 ** max(PIT_DEV)), 1)
    min_pitDev = round(fStd * (2 ** min(PIT_DEV)), 1)
    
    UNALLOWED_BASE_FREQ.append(fStd)
    TONE_FREQS.append(fStd)

# Ensure random order
random.shuffle(TONE_FREQS)

# Generate core sound stimuli
sound_gen = sg.SoundGen(par["SAMPLE_RATE"], par["TAU"]) 

#7: RUN EXPERIMENT 
control.start(skip_ready_screen = True)

# Rename output data 
exp.data.rename(f"sub-{exp.subject:02d}_ses-{sesh}_task-{exp.name}_ts-{ts}.csv")   
exp.events.rename(f"sub-{exp.subject:02d}_ses-{sesh}_task-{exp.name}_ts-{ts}.csv") 

# Present instructions and wait a minimal time needed to read instructions.
instructions.present()
exp.clock.wait(par["READING_TIME"])
keyboard.wait(keys = [misc.constants.K_SPACE])
cross.present()

# Whenever the participants wants to take a break, stop for the maximum rest time. ### TODO
block_idx = 0
trial_idx = 0

# Iterate through the trials until the participants wants to break.
while trial_idx < len(trials):

    # On each new block, change the tone frequency (similar to main task)
    tone_pitch = TONE_FREQS[block_idx]

    # Initialize
    resting = False
    confidence_key, confidence_rt = None, None

    # Select the current delta (trial) and create the sequence.
    current_delta = trials[trial_idx]
    cross.present()
    sequence, duration_samples = sound_gen.generate_sequence(
                                      tone_pitch,
                                      par["MAX_AMPLITUDE"],
                                      par["NUM_HARMONICS"], 
                                      par["TONE_DURATION"],
                                      par["HARMONIC_FACTOR"],
                                      par["ISI"], 
                                      par["NO_TONES"], 
                                      par["DISPLACED_TONE"],
                                      current_delta,
                                      int(tone_loudness)
                                      )
    
    # 1). Play the generated sound sequence and wait until the end.
    audio_start = exp.clock.time
    sd.play(sequence, par["SAMPLE_RATE"])
    sd.wait()

    # 2.) Ask for delay
    delay.present()
    keyboard.clear()
    delay_key, delay_rt = keyboard.wait(
        keys = par["RESPONSE_KEYS_DELAY"],
        duration = par["RESPONSE_TIME"])
    if delay_key is None:
        delay_rt = None

    # If spacebar pressed, the participant wants to take a short break.
    elif delay_key == 32:

        # Display resting screen.
        rest = stimuli.TextScreen(
            heading        = par["REST_HEADING"] + f"  {block_idx + 1}",
            heading_size   = par["HEADING_SIZE"],
            heading_bold   = True,
            heading_colour = par["WHITE"],               
            text           = par["REST_TEXT"],
            text_size      = par["TEXT_SIZE"],
            text_colour    = par["WHITE"])
        rest.present()
        rest_start = exp.clock.time

        # Rest periods designate exprimental blocks.
        block_idx += 1
        resting = True

        # Wait for maximum resting time
        while exp.clock.time - rest_start < par["REST_TIME"]:
            
            # End the loop, if participant presses the spacebar again.
            keys_rest = keyboard.read_out_buffered_keys()
            if keys_rest and keys_rest[0] == 32:

                # To continue, clear the keys and screen.
                keyboard.clear()
                cross.present()
                break

    # 3.) Ask for confidence 
    if not resting:
        confidence.present()
        keyboard.clear()
        confidence_key, confidence_rt = keyboard.wait(
            keys = par["RESPONSE_KEYS_CONFIDENCE"],
            duration = par["RESPONSE_TIME"])
        if confidence_key is None:
            confidence_rt  = None
        
        # If spacebar pressed, the participant wants to take a short break.
        elif confidence_key == 32:

            # Display resting screen.
            rest.present()
            rest_start = exp.clock.time

            # Rest periods designate exprimental blocks.
            block_idx += 1
            resting = True

            # Wait for maximum resting time
            while exp.clock.time - rest_start < par["REST_TIME"]:
                
                # End the loop, if participant presses the spacebar again.
                keys_rest = keyboard.read_out_buffered_keys()
                if keys_rest and keys_rest[0] == 32:

                    # To continue, clear the keys and screen.
                    keyboard.clear()
                    cross.present()
                    break

    # 4.) Save data per trial
    exp.data.add([
        exp.subject,
        sesh,
        block_idx + 1,
        trial_idx + 1,
        par["ISI"],
        tone_pitch,
        current_delta,
        abs(current_delta),
        delay_key,
        delay_rt,
        confidence_key,
        confidence_rt
    ])
    
    # Advance to the next trial, unless the participant took a break:
    # in that case, repeat the current trial (don't increment trial_idx).
    if not resting:
        trial_idx += 1

goodbye_message.present()
exp.clock.wait(par["READING_TIME"])

#8: END EXPERIMENT
control.end()