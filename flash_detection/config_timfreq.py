#! /usr/bin/env python
# Time-stamp: <20-11-2026, m.utrosa@bcbl.eu>
'''
Configuration of variables for creation of main task stimuli and presentation of the task.
Requires Expyriment version 1.0.0
'''
from pathlib import Path
from expyriment import design, control, stimuli, misc, io

# 00. Directories -----------------------------------------------------------------------
n_blocks = 1
homePath = Path("/home/mutrosa/Documents/projects/")
projPath = homePath / "auditory_paradigms" / "flash_detection"
outPath  = projPath / "tests"
outPath.mkdir(exist_ok=True, parents=True)
write_wav = True

# 01. PARAMETERS ------------------------------------------------------------------------
params = {
    
    # Overall structure of the experimental session ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    "DEVELOP_MODE" : True,
    "NO_MRI_RUNS" : 5,       # How many functional runs are in one session?
    "RUN_DURATION_MIN" : 12, # Planned duration of the functional run in minutes
                             # ≠ to actual duration because GAPS between deviants
                             # are randomly sampled, and once all deviants are placed in
                             # in the planned duration, the remaining standard tones are
                             # truncated to a random number between MIN_STD_END and 
                             # MAX_STD_END.

    # Timing and pitch deviant tones ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    "TIM_DEVS"    : [4, 8, 13, 19, 27, 36, 48, 63, 80, 100, 125], # msec
    "PIT_DEVS"    : [1/600, 1/200, 1/97, 1/55, 1/27, 1/16, 1/11, 1/7, 1/5, 1/4, 1/3], # semitones
                    # If base 440, freqDev: 440.5, 441.5, 443, 445.6, 451,4, 459.5, 468.6, 485.8, 505.4, 523.3, 554.4
    "TIM_DEV_REP" : 2, # How many times does a deviation repeat per run?
    "PIT_DEV_REP" : 2, # How many times does a deviation repeat per run?
    "TIME_BETWEEN_DEVS_MIN" : 4500,  # ms - Friston et al. (1999)
    "TIME_BETWEEN_DEVS_MAX" : 6500,  # ms - Friston et al. (1999)
    "NO_DEV_PERIOD_TIME" : 20, # sec - duration of the "silent" period
                               # Corresponds to a longer period of standard tones
    "NO_DEV_PERIOD_REP"  : 4,  # How many "silent" periods occur in one run?
                               # Excluding the "silent" periods at the start & end.

    # Standard tones ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    "FREQ_MIN" : 200,  # Hz
    "FREQ_MAX" : 500,  # Hz
    "MIN_STD_END" : 4, # Min. no. of standards at the end of the sequence (inclusive)
    "MAX_STD_END" : 6, # Max. no. of standards at the end of the sequence (insclusive)
    "ISI_MIN"  : 500,  # Min. duration of ISI in ms
    "ISI_MAX"  : 500,  # Max. duration of ISI in ms
    "ISI_STEP" : 1,    # Step size of the ISI range

    # Flash events (distractor task) ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    "FLASH_POSITION" : (0, 0), # (0,0) is the center of the screen
    "FLASH_RADIUS"   : 45,     # Size of the disk
    "FLASH_PROB"     : 0.05,   # Probability of the flash
    "FLASH_REP_MAX"  : 2,      # How many times max can the disk flash?
                               # If 4, it means there could be 1, 2, 3 or 4
                               # flashes per tone period (tone duration + 
                               # ISI. That's the max because we only
                               # have 4 buttons in the MRI response box.
    "FLASH_ISI_MIN"  : 60,     # Longer than FLASH_DURATION
    "FLASH_ISI_MAX"  : 70,     # Small enough so that flashes fit within tone ISI
    "FLASH_DURATION" : 50,     # How long is the stimulus that flashes presented for?

    ## Responses
    # In the MRI, the rainbow response pad is 1234, while the white one is abcd.
    "DETECTION_SYMBOL"   : [misc.constants.K_1, misc.constants.K_2, misc.constants.K_3, misc.constants.K_4],
    "DETECTION_ASCII"    : ['49', '50', '51', '52'],
    "MAX_RESPONSE_TIME" : 2000, # ms; max time for participant's response
    "MAX_FEEDBACK_TIME" : 1000, # ms; duration of color change for trial-by-trial response feedback
    
    # General audio settings ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ## Stimuli for main task
    "TONE_LOUDNESS"   : 85,     # dB SPL
    "TONE_DURATION"   : 50,     # msec
    "NUM_HARMONICS"   : 10,     # Number of harmonics
    "HARMONIC_FACTOR" : 0.8,    # Harmonic amplitude decay factor
    "MAX_AMPLITUDE"   : 1.14,   # Defined through a simulation
    "SAMPLE_RATE"     : 48000,  # Hz
    "TAU"             : 5,      # Ramping window in msec
    
    ## Sound stimuli in localizer
    "SOUND_STRATA"     : 84,   # the total amount of available sounds
    "SOUND_DURATION"   : 1000, # msec
    "SOUND_REP_PROB"   : .05,  # low enough to be stimulating/challenging

    # General visual settings ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    "CANVAS_SIZE"             : (1920,  1200), # Linux Mint monitor resolution.
    "FIXATION_CROSS_SIZE"     : (40, 40),
    "FIXATION_CROSS_POSITION" : (0, 0),
    "FIXATION_CROSS_WIDTH"    : 5,
    "HEADING_SIZE"            : 30, 
    "TEXT_SIZE"               : 25,

    ## Colors
    "BLACK"   : (0, 0, 0),       # screen background
    "WHITE"   : (255, 255, 255), # fixation cross
    "CORRECT" : (70, 255, 255),  # cyan; color contrast on black is super (17.01)
    "WRONG"   : (255, 234, 0),   # yellow; color contrast on black is super (17.02)
    "GRAY"    : (158, 88, 238),  # gray; color contrast on black is ?? (??)
    
    # Text ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    "INTRO_HEADING"   : f"Welcome to the ",
    "INTRO_TEXT_TASK" : f"When the task starts, you will see a small white + symbol in the center of the screen.\n"
                        "Please keep looking at it for the entire duration of the task (12 min).\n\n"
                        "From time to time, a white circle will briefly replace the + symbol.\n"
                        "Your job is to count how many times you see the circle appear and press the corresponding button.\n "
                        "The circle may flash either once or twice.\n\n"
                        "If you counted correctly and were fast enough, the + symbol will change color to bright blue.\n"
                        "If you made a mistake or were too slow, the + symbol will change color to bright yellow.\n\n"
                        "You will also hear a series of sounds. These are unrelated to your task.\n"
                        f"We will repeat this task {n_blocks} times.\n"
                        "You will have short breaks in between each repetition.\n\n\n"
                        "It is very important that you try to NOT MOVE your arms, legs, or head until the break.\n\n"
                        "Thank you so much and good luck!\n\n\n"
                        "Whenever you are ready to start, press any button.",
    "INTRO_TEXT_LOC"  :  f"When the task starts, you will see a white + symbol in the center of the screen.\n"
                        "Please look at the + symbol for the entire duration of the task (10 min).\n\n"
                        "You will hear a series of short sounds (animals, speech, or tools).\n"
                        "Sometimes, the same sound will play twice in a row.\n"
                        "When you hear a sound repeat, press any button as fast as you can.\n\n"
                        "If you you were correct and fast enough, the + symbol will change color to bright blue.\n"
                        "If you made a mistake or were too slow, the + symbol will change color to bright yellow.\n\n"
                        "Each sound series will be separated by a longer silent period.\n"
                        "During these periods, please just relax and stay still.\n\n"
                        "It is very important that you try to NOT MOVE your arms, legs, or head until the break.\n\n"
                        "Thank you so much and good luck!\n\n\n"
                        "Whenever you are ready to start, press any button.",

    "MRI_HEADING"  : "SCANNER CALIBRATION",
    "MRI_TEXT"     : "Please do not move. The scanner is calibrating.\n\n"
                     "You will shortly have a break.\n"
                     "Please try to NOT MOVE your body or head until the break.\n\n"
                     "Thank you very much!",

    "REST_HEADING" : "BREAK TIME",
    "REST_TEXT"    : "\n\nPlease take a moment to rest and move your body as needed.\n\n"
                     "Whenever you are ready to continue, press any button.",
    

    "TASK_END_HEADING" : "You have reached the end of the ", 
    "TASK_END_TEXT"    : "Thank you so much!\n\n",

    "END_HEADING"      : "The End of the Experiment", 
    "END_TEXT"         : "Thank you so much for your participation!\n\n",
    "READING_TIME": 30 # ms; ensures that the participant reads the instructions
                       # at the start & end of the experiment
}

# 02. FUNCTIONS -------------------------------------------------------------------------
def feedback_flash(current_event, response, good, bad, run_performance):
    '''
    Determines the response category for a given response in the flash counting task.
    Gives feedback by changing the color of the fixation cross.
    
    Parameters:
    - current_event: The number of flashes in the current event.
    - response: The identity of the key pressed in ASCII code.
    - good: A class implementing fixation cross for correct responses.
    - bad: A class implementing fixation cross for wrong responses.

    Returns:
    - perfo_code: The response category (str).
    - run_performance: Tracking performance across trials (dict).
    '''
    perfo_code = None
    
    # ----- Response trials ----- 
    if response is not None:
        
        # Compare variables of the same type (str)
        response_str = chr(response)
        current_event_str = str((int(current_event)))

        # ----- Correct count -----
        if current_event_str == response_str:
            good.present()
            run_performance["CORRECT"] += 1
            perfo_code = "CORRECT"
        
        # ----- Incorrect count ----- 
        else:
            bad.present()
            run_performance["INCORRECT"] += 1
            perfo_code = "INCORRECT"
   
    # ----- No response trials ----- 
    else:
        bad.present()
        run_performance["INCORRECT"] += 1
        perfo_code = "INCORRECT"

    return perfo_code, run_performance

def twitch(stimulus, duration, isi, screen, exp, keyboard, n_reps):
    '''
    Presents a flash, which is presented for the specified time and 
    then removed from the canvas screen. The empty screen is presented 
    for the same waiting time before another flash is drawn on the canvas.
    '''
    for _ in range(n_reps):

        # Present the stimulus for the specified duration
        st_int = stimulus.present()

        # Subtract the the time it took to execute
        w1_int = duration - st_int
        
        # Wait for corrected flash duration
        if w1_int > 0:
            exp.clock.wait(w1_int)

        # Present the screen (without the stimulus)
        sc_int = screen.present() # get time it took to execute

        # Wait until presenting the stimulus again
        if isi:
            # Subtract the the time it took to execute
            w2_int = isi - sc_int
            
            # Wait for corrected flash duration
            if w2_int > 0:
                exp.clock.wait(w2_int)