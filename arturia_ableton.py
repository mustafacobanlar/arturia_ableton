import mido
import time

# Define track notes and their corresponding track numbers
track_notes = {44:1, 45: 2, 46:3, 47:4, 48:5, 49:6, 50:7, 51:8}
output_notes = {1:71, 2:72, 3:73, 4:74, 5:75, 6:76, 7:77, 8:78}
in_notes = {1:77, 2:78, 3:79, 4:80, 5:81, 6:82, 7:83, 8:84}
auto_notes = {1: 83, 2: 84, 3: 85, 4: 86, 5: 87, 6: 88, 7:89, 8:90}
knob_current = {1:100, 2:100, 3:100, 4:100, 5:100, 6:100, 7:100, 8:100, 9:100, 10:100, 11:100, 12:100, 13:100, 14:100, 15:100, 16:100}
knob_assignments = {10, 74, 71, 76, 77, 93, 73, 75, 114, 18, 19, 16, 17, 91, 79, 72}
knob_notes = {10: 1, 74: 2, 71: 3, 76: 4, 77: 5, 93: 6, 73: 7, 75:8, 114:9, 18:10, 19:11, 16:12, 17:13, 91:14, 79:15, 72:16}

# Define the 8x4 note matrix
note_matrix = {
    1: [1, 2, 3, 4],
    2: [5, 6, 7, 8],
    3: [9, 10, 11, 12],
    4: [13, 14, 15, 16],
    5: [17, 18, 19, 20],
    6: [21, 22, 23, 24],
    7: [25, 26, 27, 28],
    8: [29, 30, 31, 32]
}

active_track = 1
knob_sensitivity = 2

# Automatically select ports
input_ports = mido.get_input_names()
output_ports = mido.get_output_names()

input_port_name = next((p for p in input_ports if "Arturia BeatStep" in p and "Bridge" not in p), None)
output_port_name = next((p for p in output_ports if "Beatstep Bridge" in p), None)

if not input_port_name:
    raise Exception("No valid Arturia Beatstep input port found.")
if not output_port_name:
    raise Exception("No valid Beatstep Bridge output port found.")

print(f"Using MIDI Input Port: {input_port_name}")
print(f"Using MIDI Output Port: {output_port_name}\n")

# Open the selected ports
with mido.open_input(input_port_name) as inport, mido.open_output(output_port_name) as outport:
    for msg in inport:
        if msg.type == 'note_on':
            if 44 <= msg.note <= 51:
                track = track_notes[msg.note]
                active_track = track
                print(f"Track {active_track} activated")
            elif 36 <= msg.note <= 39 and active_track is not None:
                index = msg.note - 36
                if active_track in note_matrix:
                    note_to_send = note_matrix[active_track][index]
                    print(f"Triggering matrix note {note_to_send} for track {active_track}")
                    outport.send(mido.Message('note_on', note=note_to_send, velocity=127))
                    time.sleep(0.05)
                    outport.send(mido.Message('note_off', note=note_to_send, velocity=0))
            elif msg.note == 40:
                out_note = output_notes[active_track]
                print(f"Sending MIDI Note {out_note} (Track {active_track} Trigger)")
                outport.send(mido.Message('note_on', note=out_note, velocity=127))
                time.sleep(0.05)
                outport.send(mido.Message('note_off', note=out_note, velocity=0))
            elif msg.note == 41:
                out_note = in_notes[active_track]
                print(f"Sending MIDI Note {out_note} (Track {active_track} Trigger)")
                outport.send(mido.Message('note_on', note=out_note, velocity=127))
                time.sleep(0.05)
                outport.send(mido.Message('note_off', note=out_note, velocity=0))
            elif msg.note == 42:
                out_note = auto_notes[active_track]
                print(f"Sending MIDI Note {out_note} (Track {active_track} Trigger)")
                outport.send(mido.Message('note_on', note=out_note, velocity=127))
                time.sleep(0.05)
                outport.send(mido.Message('note_off', note=out_note, velocity=0))
            elif msg.note == 43:
                print(f"Triggering single function")
                outport.send(mido.Message('note_on', note=msg.note, velocity=127))
                time.sleep(0.05)
                outport.send(mido.Message('note_off', note=msg.note, velocity=0))
        elif msg.type == 'control_change':
            # Send the general stop button and main knob message
            if msg.control in (1, 7):
                # Remap 1 → 17 and 7 → 18
                if msg.control == 1:
                    new_control = 17
                elif msg.control == 7:
                    new_control = 18

                outport.send(
                    mido.Message(
                        'control_change',
                        control=new_control,
                        value=msg.value,
                        channel=msg.channel
                    )
                )
                continue
            # Handle knob value refinement and messaging
            if msg.control in knob_assignments:
                knob_track = knob_notes[msg.control]
                knob_value = knob_current[knob_track]

                if msg.value < 50:
                    new_value = knob_value + knob_sensitivity
                elif msg.value > 50:
                    new_value = knob_value - knob_sensitivity

                new_value = max(0, min(127, new_value))
                outport.send(mido.Message('control_change', control=knob_notes[msg.control], value=new_value))
                knob_current[knob_track] = new_value
