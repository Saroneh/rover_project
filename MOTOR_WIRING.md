# Motor Wiring Guide for Rover Project

## Overview
This guide documents the wiring setup for the rover's motor system using **MD10C R3 Cytron motor drivers** with Raspberry Pi GPIO control.

## Hardware Components

### Motors
- **2x DC Motors** (any voltage compatible with MD10C R3)
- **Left Motor**: Connected to first MD10C R3 driver
- **Right Motor**: Connected to second MD10C R3 driver

### Motor Drivers
- **2x MD10C R3 Cytron Motor Drivers**
- **Features**: 
  - 13A continuous current
  - 30A peak current
  - PWM speed control
  - Direction control
  - Supports 6V-30V motors

## Wiring Connections

### Left Motor Driver (MD10C R3 #1)
| MD10C R3 Pin | GPIO Pin | BCM Pin | Description |
|--------------|----------|---------|-------------|
| DIR          | GPIO 17  | 11      | Direction control (High=Forward, Low=Backward) |
| PWM          | GPIO 18  | 12      | Speed control (PWM 0-100%) |
| GND          | GND      | 6, 9, 14, 20, 25, 30, 34, 39 | Ground reference |

### Right Motor Driver (MD10C R3 #2)
| MD10C R3 Pin | GPIO Pin | BCM Pin | Description |
|--------------|----------|---------|-------------|
| DIR          | GPIO 23  | 16      | Direction control (High=Forward, Low=Backward) |
| PWM          | GPIO 24  | 18      | Speed control (PWM 0-100%) |
| GND          | GND      | 6, 9, 14, 20, 25, 30, 34, 39 | Ground reference |

### Power Connections
| Component | Connection | Notes |
|-----------|------------|-------|
| Motor Drivers VIN | Battery/Power Supply (+) | 6V-30V depending on motors |
| Motor Drivers GND | Battery/Power Supply (-) | Common ground |
| Raspberry Pi GND | Battery/Power Supply (-) | **CRITICAL**: Common ground |

## GPIO Pin Layout
```
Raspberry Pi GPIO Layout (BCM numbering):

     3V3  (1) (2)  5V
   GPIO2  (3) (4)  5V
   GPIO3  (5) (6)  GND
   GPIO4  (7) (8)  GPIO14
     GND  (9) (10) GPIO15
  GPIO17 (11) (12) GPIO18  ← Left Motor (DIR, PWM)
  GPIO27 (13) (14) GND
  GPIO22 (15) (16) GPIO23  ← Right Motor DIR
     3V3 (17) (18) GPIO24  ← Right Motor PWM
  GPIO10 (19) (20) GND
   GPIO9 (21) (22) GPIO25
  GPIO11 (23) (24) GPIO8
     GND (25) (26) GPIO7
   GPIO0 (27) (28) GPIO1
   GPIO5 (29) (30) GND
   GPIO6 (31) (32) GPIO12
  GPIO13 (33) (34) GND
  GPIO19 (35) (36) GPIO16
  GPIO26 (37) (38) GPIO20
     GND (39) (40) GPIO21
```

## Wiring Diagram
```
┌─────────────────┐    ┌────────────────┐    ┌──────────┐
│   Raspberry Pi  │    │  MD10C R3 (#1) │    │ Left     │
│                 │    │                │    │ Motor    │
│  GPIO17 (11) ───┼────┤ DIR            │    │          │
│  GPIO18 (12) ───┼────┤ PWM        M+  ├────┤ +        │
│     GND (20) ───┼────┤ GND        M-  ├────┤ -        │
│                 │    │            VIN ├────┤          │
└─────────────────┘    └────────────────┘    └──────────┘
                              │
                              │ VIN
                              │
┌─────────────────┐    ┌────────────────┐    ┌──────────┐
│   Raspberry Pi  │    │  MD10C R3 (#2) │    │ Right    │
│                 │    │                │    │ Motor    │
│  GPIO23 (16) ───┼────┤ DIR            │    │          │
│  GPIO24 (18) ───┼────┤ PWM        M+  ├────┤ +        │
│     GND (25) ───┼────┤ GND        M-  ├────┤ -        │
│                 │    │            VIN ├────┤          │
└─────────────────┘    └────────────────┘    └──────────┘
                              │
                              │ VIN
                              │
                    ┌─────────┴─────────┐
                    │   Power Supply    │
                    │   (6V - 30V)      │
                    │                   │
                    │   +────────────   │
                    │   -────────────   │ ← Common Ground
                    └───────────────────┘
```

## Software Configuration

### Pin Assignment in Code
```python
# Left motor (MD10C R3 #1)
left_motor_pins = {
    'dir': 17,  # GPIO 17 - Direction control
    'pwm': 18   # GPIO 18 - PWM speed control
}

# Right motor (MD10C R3 #2)  
right_motor_pins = {
    'dir': 23,  # GPIO 23 - Direction control
    'pwm': 24   # GPIO 24 - PWM speed control
}
```

### Control Logic
- **Direction Pin**: 
  - `High (1)` = Forward
  - `Low (0)` = Backward
- **PWM Pin**: 
  - `0%` = Stopped
  - `100%` = Full speed
  - Any value 0-100% for variable speed

## Safety Considerations

### Electrical Safety
1. **Common Ground**: Ensure Raspberry Pi and motor drivers share common ground
2. **Voltage Isolation**: Motor power (6V-30V) is separate from Pi power (5V)
3. **Current Protection**: MD10C R3 has built-in current limiting
4. **Reverse Polarity**: MD10C R3 has reverse polarity protection

### Software Safety
1. **Graceful Shutdown**: Always call `motor_controller.cleanup()` on exit
2. **Speed Limiting**: Speed values are clamped to 0.0-1.0 range
3. **Error Handling**: All motor operations include try-catch blocks
4. **Stop on Error**: Motors automatically stop if exceptions occur

## Testing Procedure

### 1. Hardware Test (No Pi)
```bash
# Check motor drivers with multimeter:
# - VIN should show battery voltage
# - GND should be connected to battery negative
# - DIR and PWM pins should be isolated from motor power
```

### 2. Software Test (With Pi)
```bash
# Run the motor integration test:
python3 test_motor_integration.py

# Expected output:
# - GPIO environment detection
# - Motor controller initialization
# - Movement tests (forward, backward, turns)
# - Individual motor control
# - Successful cleanup
```

### 3. Incremental Testing
1. **Power On**: Check all connections, no smoke
2. **GPIO Setup**: Verify pins are configured correctly
3. **Low Speed**: Test at 10% speed first
4. **Direction Test**: Verify forward/backward on each motor
5. **Full Speed**: Gradually increase to 100%

## Troubleshooting

### Common Issues

#### Motors Don't Move
- **Check Power**: Verify battery voltage at VIN pins
- **Check Connections**: Ensure DIR/PWM pins connected to correct GPIO
- **Check Ground**: Verify common ground between Pi and drivers
- **Check Code**: Ensure PWM value > 0

#### Motors Move Wrong Direction
- **Swap Motor Wires**: Switch M+ and M- on the motor driver
- **Or Fix in Software**: Invert the direction logic in code

#### Intermittent Operation
- **Loose Connections**: Check all wire connections
- **Power Supply**: Ensure adequate current capacity
- **GPIO Issues**: Check if other processes are using GPIO pins

#### Pi Crashes/Reboots
- **Power Supply**: Motor drivers drawing too much power from Pi
- **Use Separate Supply**: Motors and Pi should have separate power sources
- **Check Wiring**: Short circuit protection

### Debugging Commands
```bash
# Check GPIO status
gpio readall

# Check running processes using GPIO
sudo lsof /dev/gpiomem

# Monitor motor controller logs
tail -f /var/log/rover.log

# Test individual GPIO pins
echo "out" > /sys/class/gpio/gpio17/direction
echo "1" > /sys/class/gpio/gpio17/value
```

## Performance Specifications

### MD10C R3 Cytron Driver
- **Operating Voltage**: 6V - 30V
- **Continuous Current**: 13A
- **Peak Current**: 30A  
- **PWM Frequency**: Up to 20kHz
- **Logic Voltage**: 3.3V - 5V compatible

### Raspberry Pi GPIO
- **Output Voltage**: 3.3V
- **Current per Pin**: 16mA max
- **PWM Resolution**: Software PWM (variable)
- **PWM Frequency**: 1kHz (configurable)

## Maintenance

### Regular Checks
1. **Connections**: Inspect wire connections monthly
2. **Heat**: Check for overheating in drivers/motors
3. **Performance**: Monitor for speed/torque degradation
4. **Logs**: Review error logs for patterns

### Replacement Schedule
- **Motors**: Replace brushes as needed
- **Drivers**: Typically last years with proper use
- **Wiring**: Inspect for wear, replace if damaged

---

**Created**: August 28, 2025  
**Version**: 1.0  
**Last Updated**: Day 3 - Motor Integration Complete  
**Status**: Tested and verified on development environment
