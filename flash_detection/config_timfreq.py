#! /usr/bin/env python
# Time-stamp: <14-12-2026, m.utrosa@bcbl.eu>
'''
Configuration of variables for creation of main task stimuli and presentation of the task.
Requires Expyriment version 1.0.0
'''
from pathlib import Path
import numpy as np
from expyriment import design, control, stimuli, misc, io

# 00. Directories -----------------------------------------------------------------------
n_blocks = 1
homePath = Path("/home/mutrosa/Documents/projects/")
projPath = homePath / "auditory_paradigms" / "flash_detection"
locPath  = homePath / "auditory_paradigms" / "localizer"
outPath  = projPath / "tests"
outPath.mkdir(exist_ok=True, parents=True)
write_wav = True
main_task_on = False
localizer_on = True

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

    # Localizer stimuli ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    "AUDIOFILE_REGEX" : "**/*.wav",
    "LOC_REP"             : 1,    # number of repetitions
    "LOC_TRIALS"          : 10,   # the number of equally long sound and silence pairs
    "SOUNDS_PER_SEQUENCE" : 30,   # determines the length of trials; each sound is 1 sec
    "SOUND_STRATA"        : 84,   # the total amount of available sounds
    "SOUND_DURATION"      : 1000, # msec
    "SOUND_REP_PROB"      : .05,  # low enough to be stimulating/challenging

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
    # "CANVAS_SIZE"             : (1280, 800), # MRI monitors: 1024x768 (old), 1280x800 (new)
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
def create_soundtrack(sound_strata, sequence_len, rep_prob, sequence_no):
    '''
    Generates sounds sequences with the following constraints:
    (a) Each sound has a probability of repetition defined by rep_prob.
    (b) The last two and first three sounds in the experiment are always unique.
    (c) Sounds are distributed randomly across the experiment.
    (d) All sounds are used fairly, avoiding selection bias.

    Parameters:
    - sound_strata: A list of all loaded sounds.
    - sequence_len: The number of sounds per sequence.
    - rep_prob: The probability of a sound repeating within the experiment.
    - sequence_no: The total number of sequences.

    Returns:
    - sequences: A list of lists (sound sequences) with the above constraints.
    '''

    # Calculate the number of unique and repeated sounds across the sequences.
    total_sounds = sequence_len * sequence_no
    n_reps_float = rep_prob * total_sounds
    n_reps = int(np.floor(n_reps_float) + (np.random.rand() < (n_reps_float - np.floor(n_reps_float))))
    n_norep_max = total_sounds - n_reps
    if n_reps > total_sounds - 5:
        raise ValueError("Probability of repetitions is too high.")

    # If the number of sounds needed in total is larger then the number of available sounds,
    # prolong the sound strata by looping through it multiple times.
    n_loops = int(np.ceil(total_sounds / len(sound_strata)))

    # Create a list of non-repeated sounds. A repetition is when two sounds repeat consecutively.
    resample = True
    while resample:
        all_strata_sounds = [sound_strata[u] for _ in range(n_loops) for u in np.random.permutation(len(sound_strata))]
        
        # Check for sequential repetitions in the generated sequence: no previous and current sound are the same.
        resample = any([all_strata_sounds[u] == all_strata_sounds[u - 1] for u in range(1, len(all_strata_sounds))])
    
    all_unique_sounds = all_strata_sounds[:n_norep_max] # Shorten to the desired number of unique sounds.
    all_sounds = all_strata_sounds[:total_sounds] # Shorten to the desired length of the experiment.

    # Determine the indices of both sequence clashes (boundaries) and necessarily unique sounds.
    all_idx = list(range(0,len(all_sounds)))
    unique_idx = [0, 1, 2] + all_idx[-2:] # No repetitions for the last 2 and first 3 sounds in the experiment.
    boundary_idx = [[all_idx[sequence_len * n - 1]] + [all_idx[sequence_len * n]] for n in range(sequence_no)]
    boundary_idx = boundary_idx[1:] # The first pair is irrelevant (the indices of the first and last sound in the exp.)
    
    # Flatten the boundary indices list and add it to the unique_idx list.
    unique_idx = np.sort(unique_idx + [item for sublist in boundary_idx for item in sublist])

    # Determine the sound repetition indices (two values per repetition).
    resample = True
    while resample:

        # Randomly sample repetition indices, ensuring no overlap with unique_idx.
        repeat_idx = [(idx, idx + 1) for idx in np.sort(np.random.permutation(range(3, total_sounds - 1))[:n_reps])]
        flattened_repeat_idx = [x for idx_tuple in repeat_idx for x in idx_tuple]

        # Resample if idx duplicates or if any idx is in both repeat_idx and unique_idx.
        resample = any([ix0 == ix1 for ix0, ix1 in zip(flattened_repeat_idx[1:], flattened_repeat_idx[:-1])])
        resample = resample or bool(set(flattened_repeat_idx) & set(unique_idx))

        assert len(repeat_idx) == n_reps # This should be unnecessary if the resampling logic is correct.

    # Create a sequence of all sounds presented in the experiment.
    for idx1, idx2 in repeat_idx:
        repeated_sound   = all_sounds[idx1]
        all_sounds[idx2] = repeated_sound

    # Separate the all_sounds sequence into separate sequences.
    sequences = [all_sounds[sequence_len * n : sequence_len * (n + 1)] for n in range(sequence_no)]

    return sequences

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

def give_feedback(current_sound, position_in_sequence, response, good, bad):
    '''
    Determines the response category for a given response to a sound display.
    gives feedback by changing the color of the fixation cross.
    
    Parameters:
    - current_sound: The name of the sound that is currently being played (str).
    - position_in_sequence: The index of the sound in the current sound sequence (int).
    - response: The identity of the key pressed in ASCII code.
    - good: A class implementing fixation cross for correct responses (cyan).
    - bad: A class implementing fixation cross for wrong responses (yellow).

    Returns:
    - perfo_code: The response category (str).
    - run_performance: Dictionary tracking performance across runs (dict).
    - current_sound_key: The current stimuli name as obtained outside the funtion (str).
    - feeedback_status: Indicates whether feedback is given or not (boolean).
    '''
    # sounds_in_sequence is an empty dictionary. 
    # reversed_strata represents the reversed sound_strata dictionary. 
    # Dict keys are sounds names (e.g.: s3_animal_1_ramp10.wav) 
    # Dict values are expyriment audio object IDs, (e.g.: <expyriment.stimuli._audio.Audio object at 0x0000018DED268E08>).
    global sounds_in_sequence, reversed_strata, run_performance

    # Define current and previous sounds with names. 
    # Each sound presented in the experiment has a unique ID.
    # A sound repetition will have the same name but different ID.
    prev_sound_key    = sounds_in_sequence[position_in_sequence - 1] if position_in_sequence > 0 else None
    current_sound_key = reversed_strata.get(current_sound)

    # Default values
    perfo_code, feedback_status = None, None

    # Feedback structure
    if current_sound_key == prev_sound_key:
        if response is not None:
            good.present(clear = False, log_event_tag = True); run_performance["H"] += 1; perfo_code = "HIT"; feedback_status = True
        elif response is None:
            bad.present(clear = False, log_event_tag = True); run_performance["M"] += 1; perfo_code = "MISS"; feedback_status = True
    
    else:
        if response is None:
            run_performance["CR"] += 1; perfo_code = "CORR_REJECTION"; feedback_status = False
        elif response is not None:
            bad.present(clear = False, log_event_tag = True); run_performance["FA"] += 1; perfo_code = "FALSE_ALARM"; feedback_status = True

    return perfo_code, run_performance, current_sound_key, feedback_status

def play_sounds(sequence, sound_duration, exp, canvas, fixation, correct, wrong, keyboard, response_keys, log_events_sound):
    '''
    Plays one sound sequence, where sounds are presented one after the other.

    Parameters:
    - sequence: A single sequence of sounds (list) from the create_soundtrack() output.
    - sound_duration: The duration of individual sounds. All sounds need to have the same duration.
    - exp: A class implementing a basic experiment in expyriment.
    - canvas: A class implementing a canvas stimulus in expyriment.
    - fixation: A class implementing a general fixation cross in expyriment (white).
    - correct: A class implementing fixation cross for correct responses (cyan).
    - wrong: A class implementing fixation cross for incorrect responses (yellow).  
    - keyboard: A class implementing a keyboard input in expyriment.
    - response_keys: A list of accepted keys for responding (depends on the chosen response pad).
    - log_events_sound: A file containing information about events, following BIDS specification.

    Returns:
    - sounds_start: Time (float), indicating the start of the sound sequence.
    - sounds_end: Time (float), indicting the end of the sound sequence.
    '''
    global sounds_in_sequence, run_start_time, run_performance
    feedback_shown, fs = None, None
    sounds_start = exp.clock.time

    # Sound ID refers to the specific sound in the experiment
    # Sound repetitions have different sound IDs
    for count, sound_ID in enumerate(sequence):

        # Check if quit key is pressed
        keyboard.check(keys=[misc.constants.K_y])

        # Refresh the screen when feedback was given
        if feedback_shown is not None and count - feedback_shown == 2:
            canvas.present()

        # Stamp audio start time and play
        audio_start = exp.clock.time
        sound_ID.play(maxtime=sound_duration, log_event_tag=True)

        key_ASCII_audio, key_log_entry = None, None

        # Check for key presses while the sound is playing
        while sound_ID.is_playing and sound_ID.time < audio_start + sound_duration:

            # Non-blocking function to check for pressed keys
            keys = keyboard.read_out_buffered_keys()

            # ------ Key-press trials ------ 
            if keys and keys[0] != 115: # 115 is "s" from scanner sync box
                press_time = exp.clock.time
                key_ASCII_audio = keys[-1] # If multiple, we take the last key

                # Show feedback
                perf_code, run_performance, cs, fs = give_feedback(sound_ID,
                                                                   count,
                                                                   key_ASCII_audio,
                                                                   correct,
                                                                   wrong)
                
                # Logging
                if key_ASCII_audio is not None:
                    key_log_entry = {
                        "onset":      np.abs(audio_start - run_start_time) / 1000,
                        "duration":   sound_duration / 1000, # dummy duration
                        "stim_file":  cs.name,
                        "response":   chr(key_ASCII_audio),
                        "RT":         np.abs(press_time - audio_start) / 1000
                    }

        # After the sound has stopped playing
        audio_end = exp.clock.time

        # Correct sound duration for key trials
        if key_log_entry is not None:
            key_log_entry["duration"] = np.abs(audio_end - audio_start) / 1000
            log_events_sound.write(log_loc_format_fStr.format(
                                                key_log_entry["onset"],
                                                key_log_entry["duration"],
                                                key_log_entry["stim_file"],
                                                key_log_entry["response"],
                                                key_log_entry["RT"]
                                    ))

        # ------ No-key trials ------   
        if not key_ASCII_audio:
            
            # Show feedback
            perf_code, run_performance, cs, fs = give_feedback(sound_ID,
                                                               count,
                                                               key_ASCII_audio,
                                                               correct,
                                                               wrong)
            
            # Logging
            log_events_sound.write(log_loc_format_NaNs.format(
                np.abs(run_start_time - audio_start) / 1000, # onset
                np.abs(audio_end - audio_start) / 1000,      # duration
                cs.name,                                     # stim_file
                np.nan,                                      # response
                np.nan                                       # RT
            ))
        
        # Update feedback tracking and sequence record
        if fs:
            feedback_shown = count

        # Update sounds in sequence for correct feedback
        sounds_in_sequence.append(cs)

    sounds_end = exp.clock.time
    return sounds_start, sounds_end

def play_silence(null_sound, sound_duration, exp, null_number, keyboard, response_keys, log_events_null):
    '''
    Plays one silent sequence, where a single null sound is presented repetitively.

    Parameters:
    - null_sound: A single preloaded null sound.
    - sound_duration: The duration of the null sound.
    - exp: A class implementing a basic experiment in expyriment.
    - null_number: The number of null sound repetitions.
    - keyboard: A class implementing a keyboard input in expyriment.
    - response_keys: A list of accepted keys for responding (depends on the chosen response pad).
    - log_events_null: A file containing information about events, following BIDS specification.

    Returns:
    - silence_start: Time (float), indicating the start of the silence.
    - silence_end: Time (float), indicting the end of the silence.
    '''
    global run_start_time
    silence_start = exp.clock.time

    for null_event in range(null_number):

        # Check if quit key is pressed
        keyboard.check(keys=[misc.constants.K_y])

        # Refresh screen (needed if quit key is pressed)
        canvas.present()

        # Stamp audio start time and play
        null_start = exp.clock.time
        null_sound.play(maxtime=sound_duration, log_event_tag=True)

        key_ASCII_silence, key_log_entry = None, None

        # Check for key presses while the sound is playing
        while null_sound.is_playing and null_sound.time < null_start + sound_duration:

            # Non-blocking function to check for pressed keys
            keys = keyboard.read_out_buffered_keys()

            # ------ Key-press trials ------ 
            if keys and keys[0] != 115: # 115 is "s" from scanner sync box
                press_time = exp.clock.time
                key_ASCII_silence = keys[-1] # If multiple, we take the last key

                # Logging
                if key_ASCII_silence is not None:
                    key_log_entry = {
                        "onset": np.abs(null_start - run_start_time) / 1000,
                        "duration": sound_duration / 1000, # dummy duration
                        "stim_file": "null_event.wav",
                        "response": chr(key_ASCII_silence),  
                        "RT": np.abs(press_time - null_start) / 1000
                    }

        # After the sound has stopped playing
        null_end = exp.clock.time

        # Correct the sound duration for key trials
        if key_log_entry is not None:
            key_log_entry["duration"] = np.abs(null_end - null_start) / 1000
            log_events_null.write(log_loc_format_fStr.format(
                                                key_log_entry["onset"],
                                                key_log_entry["duration"],
                                                key_log_entry["stim_file"],
                                                key_log_entry["response"],
                                                key_log_entry["RT"]
                                    ))

        # ------ No-key trials ------ 
        if not key_ASCII_silence:
            log_events_null.write(log_loc_format_NaNs.format(
                np.abs(run_start_time - null_start) / 1000, # onset
                np.abs(null_end - null_start) / 1000,       # duration
                "null_event.wav",                           # stim_file
                np.nan,                                     # response
                np.nan                                      # RT
            ))
    
    silence_end = exp.clock.time
    return silence_start, silence_end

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