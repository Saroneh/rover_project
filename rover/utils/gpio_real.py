"""
Real GPIO controller for Raspberry Pi hardware.
Provides PWM support for motor speed control.
"""

import logging
try:
    import RPi.GPIO as GPIO
    RPI_AVAILABLE = True
except ImportError:
    RPI_AVAILABLE = False
    # Mock GPIO for development on non-Pi systems
    class MockGPIO:
        BCM = "BCM"
        OUT = "OUT"
        PWM = "PWM"
        
        @staticmethod
        def setmode(mode): pass
        @staticmethod
        def setup(pin, mode): pass
        @staticmethod
        def output(pin, value): pass
        @staticmethod
        def PWM(pin, freq): return MockPWM()
        @staticmethod
        def cleanup(): pass
    
    class MockPWM:
        def start(self, duty): pass
        def ChangeDutyCycle(self, duty): pass
        def stop(self): pass
    
    GPIO = MockGPIO()

logger = logging.getLogger(__name__)

class RealGPIOController:
    """Real GPIO controller for Raspberry Pi with PWM support."""
    
    def __init__(self):
        self.pins = {}
        self.pwm_instances = {}
        self.setup_complete = False
        
        if RPI_AVAILABLE:
            GPIO.setmode(GPIO.BCM)
            logger.info("GPIO controller initialized in BCM mode")
        else:
            logger.warning("RPi.GPIO not available - using mock GPIO")
    
    def setup_pin(self, pin, mode, initial=None):
        """Setup a GPIO pin with specified mode."""
        try:
            if mode == 'PWM':
                # PWM setup for motor speed control
                GPIO.setup(pin, GPIO.OUT)
                pwm = GPIO.PWM(pin, 1000)  # 1kHz frequency
                pwm.start(0)  # Start with 0% duty cycle
                self.pwm_instances[pin] = pwm
                self.pins[pin] = {'mode': 'PWM', 'pwm': pwm}
                logger.info(f"Pin {pin} setup as PWM")
            else:
                # Digital output setup
                GPIO.setup(pin, GPIO.OUT)
                if initial is not None:
                    GPIO.output(pin, initial)
                self.pins[pin] = {'mode': 'OUT', 'value': initial or False}
                logger.info(f"Pin {pin} setup as OUTPUT, initial: {initial}")
                
        except Exception as e:
            logger.error(f"Failed to setup pin {pin}: {e}")
            raise
    
    def set_pin(self, pin, value):
        """Set digital pin value (True/False or 1/0)."""
        try:
            if pin not in self.pins:
                logger.error(f"Pin {pin} not setup")
                return False
                
            if self.pins[pin]['mode'] == 'PWM':
                logger.warning(f"Pin {pin} is PWM mode, use set_pwm instead")
                return False
                
            GPIO.output(pin, bool(value))
            self.pins[pin]['value'] = bool(value)
            logger.debug(f"Pin {pin} set to {value}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set pin {pin} to {value}: {e}")
            return False
    
    def set_pwm(self, pin, duty_cycle):
        """Set PWM duty cycle (0-100)."""
        try:
            if pin not in self.pins:
                logger.error(f"Pin {pin} not setup")
                return False
                
            if self.pins[pin]['mode'] != 'PWM':
                logger.error(f"Pin {pin} is not PWM mode")
                return False
                
            # Clamp duty cycle to 0-100
            duty_cycle = max(0, min(100, duty_cycle))
            
            pwm = self.pins[pin]['pwm']
            pwm.ChangeDutyCycle(duty_cycle)
            logger.debug(f"Pin {pin} PWM set to {duty_cycle}%")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set PWM pin {pin} to {duty_cycle}: {e}")
            return False
    
    def cleanup(self):
        """Clean up GPIO resources."""
        try:
            # Stop all PWM instances
            for pin, pwm in self.pwm_instances.items():
                pwm.stop()
                logger.debug(f"Stopped PWM on pin {pin}")
            
            # GPIO cleanup
            GPIO.cleanup()
            logger.info("GPIO cleaned up")
            
            # Clear internal state
            self.pins.clear()
            self.pwm_instances.clear()
            
        except Exception as e:
            logger.error(f"GPIO cleanup failed: {e}")
    
    def get_pin_info(self):
        """Get information about all configured pins."""
        return {
            'pins': self.pins,
            'rpi_available': RPI_AVAILABLE,
            'setup_complete': self.setup_complete
        }
