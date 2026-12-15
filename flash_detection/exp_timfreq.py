#! /usr/bin/env python
# Time-stamp: <14-12-2026, m.utrosa@bcbl.eu>
'''
Requires Expyriment version 1.0.0
'''
import ast, random
import numpy as np
import pandas as pd
from pathlib import Path
import config_timfreq as c
from datetime import datetime
from expyriment import design, control, stimuli, misc, io
from config_timfreq import params, twitch, feedback_flash, create_soundtrack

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

# 01. USER-DEFINED PARAMETERS ------------------------------------------------------------
sub    = input("Enter the subject number:")
sesh   = input("Enter the session number:")
combo  = input("Enter the combo number:")
comboID, sesID, subID = int(combo), int(sesh), int(sub)
control.set_develop_mode(on = params["DEVELOP_MODE"])

# 02. PRECOMPUTED PARAMETERS -------------------------------------------------------------
tonesPath = c.outPath  / f"exp_parameter_combo-{comboID:03d}.csv"
flashPath = c.outPath  / f"exp_distractor_combo-{comboID:03d}.csv"
logsPath  = c.projPath / f"data_logs/sourcedata"
logsPath.mkdir(exist_ok=True, parents=True)

# Load the dataframe for main task (distractor)
df_flash = pd.read_csv(flashPath)
no_runs  = len(df_flash["run_idx"].unique())

# Load main task audio files for the current session and sort by run number
main_task_wavs = list(c.outPath.glob("**/*.wav"))
main_task_audio = [file_1 for file_1 in main_task_wavs if f"ses-{sesID:02d}" and f"sub-{subID:02d}" in str(file_1)]
main_task_audio.sort()

# Load audio stimuli for localizer
wav_filepaths = list(c.locPath.glob(params["AUDIOFILE_REGEX"]))

# Rule: sounds include "s3" in filename & silences "null".
filenames_sounds = [file_1 for file_1 in wav_filepaths if "s3" in str(file_1)]
filename_null    = [file_2 for file_2 in wav_filepaths if "null" in str(file_2)][0]

# Shuffle the sounds
random.shuffle(filenames_sounds)

# Specify BIDS-formatted EventFiles for localizer
## onset [sec], duration [sec], stim_file [wav],
## key [chr(ASCII)], RT [sec]
log_loc_format_fStr  = "{0:.3f}\t{1:.3f}\t{2}\t{3}\t{4:.3f}\n"
log_loc_format_NaNs  = "{0:.3f}\t{1:.3f}\t{2}\t{3}\t{4}\n"
log_task_format_fStr = "{1}\t{2}\t{3}\t{4}\n"

# 03. INITIALIZE THE EXPERIMENT ----------------------------------------------------------
# Settings to ensure that the window size fits the stimuli computer & projector in the MRI
control.defaults.opengl = 2 # OpenGL (vsync / blocking); default
control.defaults.display_resolution = params["CANVAS_SIZE"] # default is None
control.defaults.window_size = params["CANVAS_SIZE"] # relevant when running in window mode
control.defaults.window_no_frame = True              # relevant when running in window mode

# Initialize the experiment with a name following BIDS specification
exp = design.Experiment(name = "devLoc")
control.initialize(exp)

# 04. CREATE & PRELOAD THE STIMULI -------------------------------------------------------
# Handles
keyboard = io.Keyboard()

# Text
scanner_text = stimuli.TextScreen(
    params["MRI_HEADING"],
    params["MRI_TEXT"],
    heading_size=params["HEADING_SIZE"],
    heading_colour=params["WHITE"],
    text_size=params["TEXT_SIZE"],
    text_colour=params["WHITE"]
    )
instructions_loc = stimuli.TextScreen(
    params["INTRO_HEADING"] + "repetition detection experiment!",
    params["INTRO_TEXT_LOC"],
    heading_size=params["HEADING_SIZE"],
    heading_colour=params["WHITE"],
    text_size=params["TEXT_SIZE"],
    text_colour=params["WHITE"]
    )
instructions_task = stimuli.TextScreen(
    params["INTRO_HEADING"] + "counting experiment!",
    params["INTRO_TEXT_TASK"],
    heading_size=params["HEADING_SIZE"],
    heading_colour=params["WHITE"],
    text_size=params["TEXT_SIZE"],
    text_colour=params["WHITE"]
    )
goodbye_exp_message = stimuli.TextScreen(
    params["END_HEADING"],
    params["END_TEXT"],
    heading_size=params["HEADING_SIZE"],
    heading_colour=params["WHITE"],
    text_size=params["TEXT_SIZE"],
    text_colour=params["WHITE"]
    )
scanner_text.preload(); goodbye_exp_message.preload()
instructions_loc.preload(); instructions_task.preload()

# Screen and visuals
canvas = stimuli.Canvas(
	size = params["CANVAS_SIZE"],
	colour = params["BLACK"]
	)
blank_canvas = stimuli.Canvas(
	size = params["CANVAS_SIZE"],
	colour = params["BLACK"]
	)
circle = stimuli.Circle(
	radius = params["FLASH_RADIUS"],
	colour = params["WHITE"],
	position = params["FLASH_POSITION"]
	)
fix_cross = stimuli.FixCross(
	size = params["FIXATION_CROSS_SIZE"], 
	position = params["FIXATION_CROSS_POSITION"], 
	line_width = params["FIXATION_CROSS_WIDTH"], 
	colour = params["WHITE"]
	)
wrong = stimuli.FixCross(
	size = params["FIXATION_CROSS_SIZE"], 
	position = params["FIXATION_CROSS_POSITION"], 
	line_width = params["FIXATION_CROSS_WIDTH"], 
	colour = params["WRONG"]
	)
correct = stimuli.FixCross(
	size = params["FIXATION_CROSS_SIZE"], 
	position = params["FIXATION_CROSS_POSITION"], 
	line_width = params["FIXATION_CROSS_WIDTH"], 
	colour = params["CORRECT"]
	)

# Plotting
fix_cross.plot(canvas)

# Preloading for faster presentation
fix_cross.preload()
canvas.preload()
blank_canvas.preload()
wrong.preload()
correct.preload()
circle.preload()

# Audio files for localizer
silence = stimuli.Audio(str(filename_null))
sounds  = {filename: stimuli.Audio(str(filename)) for filename in filenames_sounds}
silence.preload()
for s in sounds.values():
    s.preload()

# Create preloaded soundtrack for the localizer
sound_strata = random.sample(list(sounds.items()), params["SOUND_STRATA"])
sound_strata = dict(sound_strata)

# Pair sound ID names (for expyriment presentation) and filenames (for data storage).
reversed_strata = {value: key for key, value in sound_strata.items()} # Works because values are unique!
soundtrack = create_soundtrack(
    sound_strata = list(sound_strata.values()),
    sequence_len = params["SOUNDS_PER_SEQUENCE"],
    rep_prob     = params["SOUND_REP_PROB"],
    sequence_no  = params["LOC_TRIALS"] * params["LOC_REP"]
    )

# Audio files for main task
main_audio = {mta.stem.split(f"ses-{sesID:02d}_")[1]: stimuli.Audio(str(mta)) for mta in main_task_audio}
for s in main_audio.values():
    s.preload()

# 05. RUN THE EXPERIMENT -----------------------------------------------------------------
control.start(skip_ready_screen=True)

## ---------------------------------------------------------------------------------------
## TWITCH COUNTING TASK
## ---------------------------------------------------------------------------------------
if c.main_task_on:
	task_name = "flash counting"

	# Present instructions for the counting task and wait a minimal time needed to read them.
	instructions_task.present()
	exp.clock.wait(params["READING_TIME"])
	keyboard.wait(keys=params['DETECTION_SYMBOL'])

	# Clear instructions and show a blank screen.
	instructions_task.clear_surface()
	blank_canvas.present()

	# Loop through the runs. Equivalent to looping through "main_audio" 
	# because there is one audio file per run.
	for run in range(no_runs):

		# Initialize unique timestamps, output file for flash counting task, and 
		# a dictionary to track performance on this task.
		nw = datetime.now()
		ts = int(nw.timestamp())
		keys_log = io.OutputFile(suffix=sesh, directory=str(logsPath))
		keys_log.write("onset\tduration\ttrial_type\tresponse_time\n")
		run_performance = {"CORRECT": 0, "INCORRECT": 0}

		# Extract variables specific to the current run.
		run_idx = run + 1
		flash_run = df_flash[df_flash["run_idx"] == run_idx]
		main_audio_values = main_audio.get(f"run-{run_idx:02d}")

		# Wait for onset of the functional sequence.
		keyboard.wait(keys=[misc.constants.K_s])
		canvas.present()

		# Mark the start of the functional sequence.
		run_start_time = exp.clock.time

		# Wait for 4 's' keys from the scanner to synchronize scanner & script onsets.
		keyboard.wait(keys=[misc.constants.K_s]); keyboard.wait(keys=[misc.constants.K_s])
		keyboard.wait(keys=[misc.constants.K_s]); keyboard.wait(keys=[misc.constants.K_s])
		keyboard.clear()

		# # Mark the starting time of the task.
		task_start_time = exp.clock.time

		# Play the audio stimuli ----------------------------------------------------------------------
		main_audio_values.play()

		# While playing the main task audiofile, flash the disk.
		for flash_count, row in flash_run.iterrows():

			# Extract isi and flash duration programmed for the current run.
			isi = row.isi
			n_reps = int(row.n_reps)
			flash_duration = params["FLASH_DURATION"] # single white disc presentation time

			# Wait until the onset time for the distractor
			while exp.clock.time - task_start_time < row.onset:
				if not main_audio_values.is_playing:
					break
			
			if not main_audio_values.is_playing:
				break
			
			# Start twitch at onset and measure its duration
			twons = exp.clock.time
			twitch(
					stimulus = circle,
					duration = flash_duration,
					isi      = isi,
					screen   = canvas,
					exp      = exp,
					keyboard = keyboard,
					n_reps   = n_reps
					)
			twend = exp.clock.time
			tw_duration = (twend - task_start_time) - (twons - task_start_time) # time: flash event actual

			# Collect responses only if twitched & within max response period
			response, rt, perfo_code, keys = None, None, None, None
			response_time_start = exp.clock.time

			# Check for key presses with max response time
			while exp.clock.time - response_time_start < params["MAX_RESPONSE_TIME"]:

				# Non-blocking function to check for pressed keys
				keys = keyboard.read_out_buffered_keys()

				# ------ Key-press trials ------ 
				if keys and keys[0] != 115:  # 115 is "s" from scanner sync box

					# Get time of key press
					key_press_time = exp.clock.time / 1000
					
					# Get reaction time
					rt = ((exp.clock.time - task_start_time) - (response_time_start - task_start_time)) / 1000

					# Show feedback
					response = keys[-1] # If multiple, we take the last key
					perfo_code, run_performance = feedback_flash(
						row["n_reps"],  # Actual number of flashes
						response,       # Participant's count
						correct,        # Fixation cross for correct responses
						wrong,          # Fixation cross for incorrect responses
						run_performance # Dict to store run-level performance
					)
					
					# Log the responses
					keys_log.write(f"{key_press_time - (task_start_time / 1000)}\t{tw_duration}\t{chr(response)}\t{rt}\n")

					# Refresh the screen after max time for seeing feedback
					exp.clock.wait(params["MAX_FEEDBACK_TIME"])
					canvas.present() # Refresh the screen

					# Record one response per trial
					# break # If commented out, we allow multiple keys within response window (i.e.: self-corrections)

			# ------ No-key trials ------   
			if not response:
				perfo_code, run_performance = feedback_flash(
					row["n_reps"],  # Actual number of flashes
					response,       # Participant's count
					correct,        # Fixation cross for correct responses
					wrong,          # Fixation cross for incorrect responses
					run_performance # Dict to store run-level performance
				)

				# Log the responses
				keys_log.write(f"{pd.NA}\t{tw_duration}\t{pd.NA}\t{pd.NA}\n") # Logging the actual flash duration

				exp.clock.wait(params["MAX_FEEDBACK_TIME"])
				canvas.present() # Refresh the screen

		# If for loop finished but audio is still playing, wait until it ends
		while main_audio_values.is_playing:
			pass

		# Rename the logs according to BIDS standard and save on run-level.
		keys_log.rename(f"sub-{subID:02d}_ses-{sesID:02d}_task-flashKeys_run-{run + 1:02d}_events.tsv")
		keys_log.save()

		# If the main task ends before the MRI protocol, instruct the participant to
		# keep calm and remain still.
		blank_canvas.present()
		scanner_text.present()

		# Wait for the MRI QU to end the run by pressing a key unavailable to the participant.
		keyboard.wait(keys=[misc.constants.K_e])

		# Clearing any key presses
		keyboard.clear()

		# When the MRI QU signals acquistion end, show text with performance updates.
		mainTask_performance = f'Correct: {run_performance["CORRECT"]}, Wrong: {run_performance["INCORRECT"]}'
		percent_correct = f'Percentage correct: {round((run_performance["CORRECT"] / flash_count) * 100)} %'
		mainTask_progress = f'Runs completed: {run_idx} / {no_runs}'
		mainTask_rest = stimuli.TextScreen(
			params["REST_HEADING"], 
			mainTask_performance + f"\n\n{percent_correct}" + f"\n\n{mainTask_progress}" + "\n\n" + params["REST_TEXT"],
			heading_size=params["HEADING_SIZE"],
			heading_colour=params["WHITE"],
			text_size=params["TEXT_SIZE"],
			text_colour=params["WHITE"]
			)
		mainTask_rest.present()

		# Wait for the participant to signal they are rested
		keyboard.wait(keys=params['DETECTION_SYMBOL'])
		blank_canvas.present()

	# Say thanks at the end of the counting task
	goodbye_task_message = stimuli.TextScreen(
	    params["TASK_END_HEADING"] + task_name + " task.",
	    params["TASK_END_TEXT"],
	    heading_size=params["HEADING_SIZE"],
	    heading_colour=params["WHITE"],
	    text_size=params["TEXT_SIZE"],
	    text_colour=params["WHITE"]
	)
	goodbye_task_message.present()
	exp.clock.wait(params["READING_TIME"])
	goodbye_task_message.clear_surface() 

## ---------------------------------------------------------------------------------------
## LOCALIZER TASK
## ---------------------------------------------------------------------------------------
if c.localizer_on:
	task_name = "repetition detection"

	# Decide randomly to start with silence or sound.
	start_with_sound = random.choice([True, False])

	# Present instructions for the repetition detection task.
	# Wait a minimal time needed to read the instructions.
	instructions_loc.present()
	exp.clock.wait(params["READING_TIME"])
	keyboard.wait(keys=params['DETECTION_SYMBOL'])

	# Clear and present a blank screen.
	instructions_loc.clear_surface()
	blank_canvas.present()

	# Start the localizer
	loop = 0
	for run in range(params["LOC_REP"]):

		# Initialize the log with unique timestamps
		nw = datetime.now()
		ts = int(nw.timestamp())
		localizer_log = io.OutputFile(suffix = sesh, directory = f'bids_output_{comboID:003d}')
		localizer_log.write("onset\tduration\tstim_file\ttrial_type\tresponse_time\n")
		run_performance = {"H": 0, "M": 0, "CR": 0, "FA": 0}

		# Wait for onset of the MRI sequence. Show the fixation cross at start.
		keyboard.clear()
		keyboard.wait(keys=[misc.constants.K_s])
		canvas.present()

		# Mark the start time of the functional sequence
		run_start_time = exp.clock.time

		# Wait for 4 's' keys from the scanner to synchronize scanner & script onsets
		keyboard.wait(keys=[misc.constants.K_s]); keyboard.wait(keys=[misc.constants.K_s])
		keyboard.wait(keys=[misc.constants.K_s]); keyboard.wait(keys=[misc.constants.K_s])

		# Loop through the trials
		for trial in range(params["LOC_TRIALS"]):

			# Refresh screen
			canvas.present()

			# Check if quit key is pressed
			keyboard.check(keys=[misc.constants.K_y])

			if start_with_sound:

				# Sound part
				sounds_in_sequence = []
				play_sounds(soundtrack[loop],
					params["SOUND_DURATION"],
					exp,
					canvas,
					fix_cross,
					correct,
					wrong,
					keyboard,
					params["DETECTION_SYMBOL"],
					localizer_log)

				# Refresh the screen
				canvas.present()

				# Silent part
				play_silence(silence,
					params["SOUND_DURATION"],
					exp,
					params["SOUNDS_PER_SEQUENCE"],
					keyboard,
					params["DETECTION_SYMBOL"],
					localizer_log)

				# Refresh the screen
				canvas.present()

			else:
				# Silent part
				play_silence(silence,
					params["SOUND_DURATION"],
					exp,
					params["SOUNDS_PER_SEQUENCE"],
					keyboard,
					params["DETECTION_SYMBOL"],
					localizer_log)

				# Refresh the screen
				canvas.present()

				# Sound part
				sounds_in_sequence = []
				play_sounds(soundtrack[loop],
					params["SOUND_DURATION"],
					exp,
					canvas,
					fix_cross,
					correct,
					wrong,
					keyboard,
					params["DETECTION_SYMBOL"],
					localizer_log)

				# Refresh the screen
				canvas.present()

			# Update the count
			loop += 1

		# Save the log
		localizer_log.rename(f"sub-{exp.subject:02d}_ses-{sesID:02d}_task-localizer_ts-{ts}_events.tsv")
		localizer_log.save()

		# The experiment ends before the MRI protocol. Inform the participant to keep calm and remain still.
		blank_canvas.present()
		scanner_text.present()

		# Wait for the MRI QU to end the run by pressing a key unavailable to the participant.
		keyboard.wait(keys=[misc.constants.K_e])

		# Give encouragement and performance update on all runs.
		loc_performance = f'Correct: {run_performance["H"]}, Wrong: {run_performance["FA"] + run_performance["M"]}'
		loc_progress    = f'Runs completed: {run+1}/{params["LOC_REP"]}'
		loc_rest = stimuli.TextScreen(
			"PERFORMANCE REPORT", 
			loc_performance + f"\n\n{loc_progress}",
			heading_size=params["HEADING_SIZE"],
			heading_colour=params["WHITE"],
			text_size=params["TEXT_SIZE"],
			text_colour=params["WHITE"]
			)
		loc_rest.present()
		exp.clock.wait(params["READING_TIME"])
		loc_rest.clear_surface()
		blank_canvas.present()

	# Say goodbye at the end of the localizer task
	goodbye_task_message = stimuli.TextScreen(
		params["TASK_END_HEADING"] + task_name + " task.",
		params["TASK_END_TEXT"],
		heading_size=params["HEADING_SIZE"],
		heading_colour=params["WHITE"],
		text_size=params["TEXT_SIZE"],
		text_colour=params["WHITE"]
	)
	goodbye_task_message.present()
	exp.clock.wait(params["READING_TIME"])
	goodbye_task_message.clear_surface()

## ---------------------------------------------------------------------------------------
# Say thanks & goodbye to the participant
goodbye_exp_message.present()
exp.clock.wait(params["READING_TIME"])
goodbye_exp_message.clear_surface()
control.end()