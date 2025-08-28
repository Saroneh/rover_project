"""
Motor controller implementation for the rover.
Supports both real GPIO and mock GPIO for development.
Uses MD10C R3 Cytron motor drivers with DIR/PWM control.
"""
from typing import Union
import time
import logging
from ..utils.gpio_factory import create_gpio_controller

logger = logging.getLogger(__name__)

class MotorController:
    def __init__(self, gpio_controller=None):
        """
        Initialize the motor controller.
        
        Args:
            gpio_controller: GPIO controller instance (real or mock).
                           If None, will auto-detect based on environment.
        """
        self.gpio = gpio_controller or create_gpio_controller()
        
        # MD10C R3 Cytron motor driver pin configuration
        # Each motor needs: DIR (direction) and PWM (speed)
        self.left_motor_pins = {
            'dir': 17,  # GPIO pin for left motor direction
            'pwm': 18   # GPIO pin for left motor PWM speed control
        }
        
        self.right_motor_pins = {
            'dir': 23,  # GPIO pin for right motor direction  
            'pwm': 24   # GPIO pin for right motor PWM speed control
        }
        
        # Current motor state
        self.current_speed = 0.0
        self.current_direction = 'stopped'
        
        # Setup GPIO pins
        self._setup_pins()
        logger.info("MotorController initialized with MD10C R3 Cytron drivers")
        
    def _setup_pins(self):
        """Setup all GPIO pins for motor control."""
        try:
            # Setup left motor pins
            self.gpio.setup_pin(self.left_motor_pins['dir'], 'OUT', initial=False)
            self.gpio.setup_pin(self.left_motor_pins['pwm'], 'PWM')
            
            # Setup right motor pins  
            self.gpio.setup_pin(self.right_motor_pins['dir'], 'OUT', initial=False)
            self.gpio.setup_pin(self.right_motor_pins['pwm'], 'PWM')
            
            logger.info("Motor GPIO pins setup complete")
            
        except Exception as e:
            logger.error(f"Failed to setup motor pins: {e}")
            raise
            
    def move_forward(self, speed: float = 1.0):
        """Move the rover forward at specified speed (0.0 to 1.0)."""
        try:
            speed = max(0.0, min(1.0, speed))  # Clamp speed
            self._set_motor(self.left_motor_pins, True, speed)   # Forward
            self._set_motor(self.right_motor_pins, True, speed)  # Forward
            self.current_speed = speed
            self.current_direction = 'forward'
            logger.info(f"Moving forward at speed {speed}")
        except Exception as e:
            logger.error(f"Failed to move forward: {e}")

    def move_forward_in_seconds(self, speed: float = 1.0, seconds: float = 5.0):
        """
        Move the rover forward at specified speed (0.0 to 1.0) for a given number of seconds.
        This method blocks for the duration.
        """
        try:
            logger.info(f"Moving forward at speed {speed} for {seconds} seconds")
            self.move_forward(speed)
            time.sleep(seconds)
            self.stop()
            logger.info("Timed forward movement completed")
        except Exception as e:
            logger.error(f"Timed forward movement failed: {e}")
            self.stop()

    def move_backward(self, speed: float = 1.0):
        """Move the rover backward at specified speed (0.0 to 1.0)."""
        try:
            speed = max(0.0, min(1.0, speed))  # Clamp speed
            self._set_motor(self.left_motor_pins, False, speed)   # Backward
            self._set_motor(self.right_motor_pins, False, speed)  # Backward
            self.current_speed = speed
            self.current_direction = 'backward'
            logger.info(f"Moving backward at speed {speed}")
        except Exception as e:
            logger.error(f"Failed to move backward: {e}")
        
    def turn_left(self, speed: float = 1.0):
        """Turn the rover left at specified speed (0.0 to 1.0)."""
        try:
            speed = max(0.0, min(1.0, speed))  # Clamp speed
            self._set_motor(self.left_motor_pins, False, speed)  # Left backward
            self._set_motor(self.right_motor_pins, True, speed)  # Right forward
            self.current_speed = speed
            self.current_direction = 'left'
            logger.info(f"Turning left at speed {speed}")
        except Exception as e:
            logger.error(f"Failed to turn left: {e}")
        
    def turn_right(self, speed: float = 1.0):
        """Turn the rover right at specified speed (0.0 to 1.0)."""
        try:
            speed = max(0.0, min(1.0, speed))  # Clamp speed
            self._set_motor(self.left_motor_pins, True, speed)   # Left forward
            self._set_motor(self.right_motor_pins, False, speed) # Right backward
            self.current_speed = speed
            self.current_direction = 'right'
            logger.info(f"Turning right at speed {speed}")
        except Exception as e:
            logger.error(f"Failed to turn right: {e}")
        
    def stop(self):
        """Stop all motors."""
        try:
            self._set_motor(self.left_motor_pins, True, 0.0)   # Stop with forward direction
            self._set_motor(self.right_motor_pins, True, 0.0)  # Stop with forward direction
            self.current_speed = 0.0
            self.current_direction = 'stopped'
            logger.info("Motors stopped")
        except Exception as e:
            logger.error(f"Failed to stop motors: {e}")
        
    def _set_motor(self, motor_pins: dict, forward: bool, speed: float):
        """
        Set motor direction and speed for MD10C R3 Cytron driver.
        
        Args:
            motor_pins: Dictionary with 'dir' and 'pwm' pin numbers
            forward: True for forward, False for backward
            speed: Speed from 0.0 to 1.0
        """
        try:
            # Set direction pin (True/1 = forward, False/0 = backward)
            self.gpio.set_pin(motor_pins['dir'], forward)
            
            # Set PWM speed (0-100%)
            pwm_value = int(speed * 100)
            self.gpio.set_pwm(motor_pins['pwm'], pwm_value)
            
        except Exception as e:
            logger.error(f"Failed to set motor: {e}")
            raise
        
    def get_status(self):
        """Get current motor status."""
        return {
            'speed': self.current_speed,
            'direction': self.current_direction,
            'left_motor_pins': self.left_motor_pins,
            'right_motor_pins': self.right_motor_pins,
            'gpio_info': getattr(self.gpio, 'get_pin_info', lambda: {})()
        }
    
    def set_individual_motor(self, motor: str, forward: bool, speed: float):
        """
        Control individual motor (for advanced maneuvers).
        
        Args:
            motor: 'left' or 'right'
            forward: True for forward, False for backward
            speed: Speed from 0.0 to 1.0
        """
        try:
            speed = max(0.0, min(1.0, speed))  # Clamp speed
            
            if motor == 'left':
                self._set_motor(self.left_motor_pins, forward, speed)
                logger.info(f"Left motor: {'forward' if forward else 'backward'} at {speed}")
            elif motor == 'right':
                self._set_motor(self.right_motor_pins, forward, speed)
                logger.info(f"Right motor: {'forward' if forward else 'backward'} at {speed}")
            else:
                raise ValueError(f"Invalid motor: {motor}. Use 'left' or 'right'")
                
        except Exception as e:
            logger.error(f"Failed to set individual motor {motor}: {e}")
            raise
    
    def cleanup(self):
        """Clean up GPIO resources."""
        try:
            logger.info("Cleaning up motor controller")
            self.stop()  # Stop motors before cleanup
            self.gpio.cleanup()
            logger.info("Motor controller cleanup complete")
        except Exception as e:
            logger.error(f"Motor controller cleanup failed: {e}")
    
    def __del__(self):
        """Destructor - ensure cleanup on object deletion."""
        try:
            self.cleanup()
        except:
            pass  # Ignore errors during destruction
