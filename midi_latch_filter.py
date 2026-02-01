#!/usr/bin/env python3
"""
MIDI Latch Filter for Bass Foot Pedal
======================================
This script creates a MIDI filter that:
1. Latches notes when triggered (single latch mode)
2. Sends note-off for the currently latched note when a new note is pressed
3. Has a special "heel key" that mutes all latched notes without triggering a new one
"""

import mido
import sys
from typing import Optional


class MidiLatchFilter:
    def __init__(self, heel_note: int = 36):  # Default C2 for heel key
        """
        Initialize the MIDI latch filter.
        
        Args:
            heel_note: MIDI note number for the heel key (mute all)
        """
        self.heel_note = heel_note
        self.current_latched_note: Optional[int] = None
        self.current_latched_velocity: int = 64
        self.current_latched_channel: int = 0
        
    def process_message(self, msg: mido.Message) -> list[mido.Message]:
        """
        Process a MIDI message and return a list of messages to output.
        
        Args:
            msg: Input MIDI message
            
        Returns:
            List of MIDI messages to send to output
        """
        output_messages = []
        
        # Only process note_on and note_off messages
        if msg.type not in ('note_on', 'note_off'):
            return [msg]
        
        # Treat note_on with velocity 0 as note_off
        is_note_on = msg.type == 'note_on' and msg.velocity > 0
        is_note_off = msg.type == 'note_off' or (msg.type == 'note_on' and msg.velocity == 0)
        
        if is_note_on:
            # Check if this is the heel key
            if msg.note == self.heel_note:
                # Heel key: mute all latched notes
                if self.current_latched_note is not None:
                    output_messages.append(mido.Message(
                        'note_off',
                        note=self.current_latched_note,
                        velocity=0,
                        channel=self.current_latched_channel
                    ))
                    self.current_latched_note = None
                # Don't trigger a new note for heel key
                return output_messages
            else:
                # Regular note: send note_off for currently latched note if any
                if self.current_latched_note is not None:
                    output_messages.append(mido.Message(
                        'note_off',
                        note=self.current_latched_note,
                        velocity=0,
                        channel=self.current_latched_channel
                    ))
                
                # Latch the new note
                self.current_latched_note = msg.note
                self.current_latched_velocity = msg.velocity
                self.current_latched_channel = msg.channel
                
                # Send the note_on
                output_messages.append(msg)
                
        elif is_note_off:
            # Ignore note_off messages for all keys except the heel key
            # Notes stay latched until replaced or heel key is pressed
            if msg.note == self.heel_note:
                # Heel key note_off can pass through (though we don't use it)
                pass
            else:
                # Don't send note_off for regular keys - they're latched
                pass
        
        return output_messages


def list_ports():
    """List available MIDI input and output ports."""
    print("\n=== Available MIDI Input Ports ===")
    input_ports = mido.get_input_names()
    for i, port in enumerate(input_ports):
        print(f"{i}: {port}")
    
    print("\n=== Available MIDI Output Ports ===")
    output_ports = mido.get_output_names()
    for i, port in enumerate(output_ports):
        print(f"{i}: {port}")
    
    return input_ports, output_ports


def main():
    print("MIDI Latch Filter - Bass Foot Pedal Controller")
    print("=" * 50)
    
    # List available ports
    input_ports, output_ports = list_ports()
    
    if not input_ports:
        print("\nError: No MIDI input ports found!")
        sys.exit(1)
    
    if not output_ports:
        print("\nError: No MIDI output ports found!")
        sys.exit(1)
    
    # Get user input for ports
    print("\nSelect MIDI input port number: ", end="")
    input_idx = int(input().strip())
    
    print("Select MIDI output port number: ", end="")
    output_idx = int(input().strip())
    
    # Get heel note configuration
    print("\nEnter MIDI note number for heel key (default 36 for C2): ", end="")
    heel_input = input().strip()
    heel_note = int(heel_input) if heel_input else 36
    
    print(f"\nConfiguration:")
    print(f"  Input Port: {input_ports[input_idx]}")
    print(f"  Output Port: {output_ports[output_idx]}")
    print(f"  Heel Key: Note {heel_note}")
    print(f"\nStarting MIDI filter... Press Ctrl+C to stop.")
    print("-" * 50)
    
    # Create filter
    latch_filter = MidiLatchFilter(heel_note=heel_note)
    
    # Open MIDI ports
    try:
        with mido.open_input(input_ports[input_idx]) as inport:
            with mido.open_output(output_ports[output_idx]) as outport:
                # Process messages
                for msg in inport:
                    # Debug output
                    if msg.type in ('note_on', 'note_off'):
                        velocity_info = f" vel={msg.velocity}" if msg.type == 'note_on' else ""
                        print(f"IN:  {msg.type:8} note={msg.note:3}{velocity_info}")
                    
                    # Process through filter
                    output_messages = latch_filter.process_message(msg)
                    
                    # Debug: show what we're sending
                    if msg.type in ('note_on', 'note_off'):
                        if len(output_messages) == 0:
                            print(f"     → BLOCKED (latching)")
                        else:
                            for out_msg in output_messages:
                                velocity_info = f" vel={out_msg.velocity}" if out_msg.type == 'note_on' else ""
                                print(f"OUT: {out_msg.type:8} note={out_msg.note:3}{velocity_info}")
                    
                    # Send output messages
                    for out_msg in output_messages:
                        outport.send(out_msg)
    
    except KeyboardInterrupt:
        print("\n\nStopping MIDI filter...")
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
