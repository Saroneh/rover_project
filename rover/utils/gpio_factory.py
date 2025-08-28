"""
GPIO Factory - Dynamically selects GPIO controller based on environment.
Safe fallback to mock GPIO for development.
"""

import platform
import logging

logger = logging.getLogger(__name__)

def create_gpio_controller():
    """
    Create appropriate GPIO controller based on the environment.
    
    Returns:
        GPIOController: Either RealGPIOController (on Pi) or GPIOController (mock)
    """
    try:
        # Check if we're on a Raspberry Pi
        with open('/proc/cpuinfo', 'r') as f:
            cpuinfo = f.read()
        
        if 'Raspberry Pi' in cpuinfo or 'BCM' in cpuinfo:
            # We're on a Raspberry Pi - use real GPIO
            from .gpio_real import RealGPIOController
            logger.info("Raspberry Pi detected - using RealGPIOController")
            return RealGPIOController()
        else:
            # Not on Pi - use mock GPIO
            from .gpio_mock import GPIOController
            logger.info("Non-Pi system detected - using mock GPIOController")
            return GPIOController()
            
    except FileNotFoundError:
        # /proc/cpuinfo doesn't exist (not Linux) - use mock
        from .gpio_mock import GPIOController
        logger.info("Non-Linux system detected - using mock GPIOController")
        return GPIOController()
        
    except Exception as e:
        # Any other error - fallback to mock for safety
        logger.warning(f"GPIO detection failed: {e} - using mock GPIOController")
        from .gpio_mock import GPIOController
        return GPIOController()

def get_gpio_info():
    """Get information about the current GPIO environment."""
    system = platform.system()
    machine = platform.machine()
    
    try:
        with open('/proc/cpuinfo', 'r') as f:
            cpuinfo = f.read()
        is_pi = 'Raspberry Pi' in cpuinfo or 'BCM' in cpuinfo
    except:
        is_pi = False
    
    return {
        'system': system,
        'machine': machine,
        'is_raspberry_pi': is_pi,
        'platform': platform.platform()
    }
