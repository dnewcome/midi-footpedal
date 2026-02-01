# MIDI Latch Filter - Bass Foot Pedal Controller

A Python MIDI filter designed for bass foot pedals with latching functionality and a heel mute key.

## Features

- **Single Latch Mode**: Only one note is latched at a time
- **Auto-Release**: When a new note is pressed, the previous latched note is automatically released
- **Heel Key Mute**: Special key that mutes all latched notes without triggering a new one
- **Pass-through**: All non-note MIDI messages pass through unchanged

## How It Works

1. **Press a bass note**: The note triggers and latches (stays on)
2. **Press another bass note**: The first note stops, the new note triggers and latches
3. **Press the heel key**: All latched notes stop, no new note triggers

This allows you to play sustained bass notes with your foot while freeing up your hands.

## Installation

### Prerequisites
- Python 3.8 or higher
- A MIDI input device (your foot pedal)
- A MIDI output (virtual MIDI port or hardware synthesizer)

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install mido python-rtmidi
```

## Usage

### Basic Usage

Run the script:
```bash
python midi_latch_filter.py
```

The script will:
1. List available MIDI input and output ports
2. Ask you to select which ports to use
3. Ask for the MIDI note number of your heel key (default: 36 / C2)
4. Start filtering MIDI messages

### Setting Up Virtual MIDI Ports

#### macOS
macOS has built-in virtual MIDI ports via IAC Driver:
1. Open **Audio MIDI Setup** (in Applications/Utilities)
2. Go to Window → Show MIDI Studio
3. Double-click "IAC Driver"
4. Check "Device is online"
5. You'll see "IAC Driver Bus 1" as an available port

#### Linux
Install and configure virtual MIDI ports:
```bash
# Install ALSA utilities
sudo apt-get install alsa-utils

# Create a virtual MIDI port
sudo modprobe snd-virmidi

# List MIDI ports
aconnect -l
```

#### Windows
Install a virtual MIDI driver like:
- loopMIDI (https://www.tobias-erichsen.de/software/loopmidi.html)
- virtualMIDI

## Configuration

### Heel Key Note Number

By default, the heel key is set to MIDI note 36 (C2). You can change this when starting the script or by modifying the code:

```python
latch_filter = MidiLatchFilter(heel_note=24)  # C1 instead
```

Common MIDI note numbers:
- C1: 24
- C2: 36 (default)
- C3: 48
- C4: 60 (Middle C)

## Example Setup

### Typical Signal Chain

```
Foot Pedal → MIDI Latch Filter → DAW/Synth
             (Python script)
```

1. **Physical Setup**: Connect your MIDI foot pedal to your computer
2. **Virtual MIDI**: Create a virtual MIDI port
3. **Python Script**: 
   - Input: Your physical foot pedal
   - Output: Virtual MIDI port
4. **DAW/Synth**: Listen to the virtual MIDI port

### In a DAW (e.g., Ableton, Logic, Reaper)

1. Run the script
2. Select your foot pedal as input
3. Select a virtual MIDI port as output
4. In your DAW, create a MIDI track
5. Set the track's MIDI input to the virtual MIDI port
6. Load a bass instrument
7. Play!

## Troubleshooting

### "No MIDI ports found"
- Ensure your MIDI device is connected
- On Linux, check permissions: `sudo usermod -a -G audio $USER`
- Verify MIDI setup with: `python -c "import mido; print(mido.get_input_names())"`

### Notes not latching
- Check that note_off messages are being filtered (should not appear in output)
- Verify your pedal is sending standard note_on/note_off messages

### Heel key not working
- Verify the MIDI note number your heel bar sends
- Use a MIDI monitor to check the actual note number
- Update the heel_note parameter accordingly

## Advanced Customization

### Multiple Heel Keys

If you want multiple keys to act as mute keys, modify the check:

```python
# In the process_message method, replace:
if msg.note == self.heel_note:

# With:
if msg.note in [36, 37, 38]:  # Multiple heel keys
```

### Velocity Sensitivity

The script preserves the velocity of latched notes. If you want to normalize velocity:

```python
# In the note_on handling, replace:
self.current_latched_velocity = msg.velocity

# With:
self.current_latched_velocity = 100  # Fixed velocity
```

## License

MIT License - Feel free to modify and use as needed!

## Contributing

Suggestions and improvements are welcome. This is a utility script designed for a specific use case but can be adapted for other MIDI filtering needs.
