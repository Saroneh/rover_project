"""
GPIO Mock implementation for development environment.
Compatible with RealGPIOController interface including PWM support.
"""
import logging
from gpiozero import Device
from gpiozero.pins.mock import MockFactory

# Set up mock GPIO for development
Device.pin_factory = MockFactory()

logger = logging.getLogger(__name__)

class GPIOController:
    def __init__(self):
        self.mock_mode = not self._is_running_on_pi()
        self.pins = {}  # Track pin configuration and states
        self.pwm_instances = {}  # Track PWM instances
        
        if self.mock_mode:
            logger.info("Running in GPIO Mock mode")
        else:
            logger.info("Running on Raspberry Pi with real GPIO")
        
        logger.info("Mock GPIO controller initialized")

    def _is_running_on_pi(self):
        """Check if we're running on a Raspberry Pi."""
        try:
            with open('/sys/firmware/devicetree/base/model', 'r') as f:
                return 'raspberry pi' in f.read().lower()
        except:
            return False

    def setup_pin(self, pin, mode, initial=None):
        """Setup a GPIO pin with specified mode."""
        try:
            if mode == 'PWM':
                # Mock PWM setup
                self.pwm_instances[pin] = MockPWM()
                self.pins[pin] = {'mode': 'PWM', 'pwm': self.pwm_instances[pin], 'duty_cycle': 0}
                logger.info(f"Mock pin {pin} setup as PWM")
            else:
                # Mock digital output setup
                self.pins[pin] = {'mode': 'OUT', 'value': initial or False}
                logger.info(f"Mock pin {pin} setup as OUTPUT, initial: {initial}")
                
        except Exception as e:
            logger.error(f"Failed to setup mock pin {pin}: {e}")
            raise

    def set_pin(self, pin, value):
        """Set digital pin value (True/False or 1/0)."""
        try:
            if pin not in self.pins:
                logger.error(f"Mock pin {pin} not setup")
                return False
                
            if self.pins[pin]['mode'] == 'PWM':
                logger.warning(f"Mock pin {pin} is PWM mode, use set_pwm instead")
                return False
                
            self.pins[pin]['value'] = bool(value)
            logger.debug(f"Mock pin {pin} set to {value}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set mock pin {pin} to {value}: {e}")
            return False

    def set_pwm(self, pin, duty_cycle):
        """Set PWM duty cycle (0-100)."""
        try:
            if pin not in self.pins:
                logger.error(f"Mock pin {pin} not setup")
                return False
                
            if self.pins[pin]['mode'] != 'PWM':
                logger.error(f"Mock pin {pin} is not PWM mode")
                return False
                
            # Clamp duty cycle to 0-100
            duty_cycle = max(0, min(100, duty_cycle))
            
            self.pins[pin]['duty_cycle'] = duty_cycle
            self.pins[pin]['pwm'].set_duty_cycle(duty_cycle)
            logger.debug(f"Mock pin {pin} PWM set to {duty_cycle}%")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set mock PWM pin {pin} to {duty_cycle}: {e}")
            return False

    def get_pin_state(self, pin):
        """Get the current state of a GPIO pin."""
        if pin in self.pins:
            if self.pins[pin]['mode'] == 'PWM':
                return self.pins[pin]['duty_cycle']
            else:
                return self.pins[pin]['value']
        return 0

    def get_pin_info(self):
        """Get information about all configured pins."""
        return {
            'pins': self.pins,
            'mock_mode': self.mock_mode,
            'pin_count': len(self.pins)
        }

    def cleanup(self):
        """Clean up GPIO resources."""
        try:
            # Stop all mock PWM instances
            for pin, pwm in self.pwm_instances.items():
                pwm.stop()
                logger.debug(f"Stopped mock PWM on pin {pin}")
            
            logger.info("Mock GPIO cleaned up")
            
            # Clear internal state
            self.pins.clear()
            self.pwm_instances.clear()
            
        except Exception as e:
            logger.error(f"Mock GPIO cleanup failed: {e}")


class MockPWM:
    """Mock PWM class that mimics RPi.GPIO PWM interface."""
    
    def __init__(self):
        self.duty_cycle = 0
        self.running = False
    
    def start(self, duty):
        """Start PWM with initial duty cycle."""
        self.duty_cycle = duty
        self.running = True
        logger.debug(f"Mock PWM started with {duty}% duty cycle")
    
    def ChangeDutyCycle(self, duty):
        """Change PWM duty cycle."""
        self.duty_cycle = duty
        logger.debug(f"Mock PWM duty cycle changed to {duty}%")
    
    def set_duty_cycle(self, duty):
        """Set PWM duty cycle (alternative method name)."""
        self.ChangeDutyCycle(duty)
    
    def stop(self):
        """Stop PWM."""
        self.running = False
        self.duty_cycle = 0
        logger.debug("Mock PWM stopped")
