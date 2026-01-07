#!/usr/bin/env python3
"""
Verification script to demonstrate the wait action fix.
This shows that the wait action now properly uses the argument value.
"""

import time
from unittest.mock import patch, MagicMock

# Mock pyautogui before importing handler
import sys
sys.modules['pyautogui'] = MagicMock()

from src.oagi.handler.pyautogui_action_handler import PyautoguiActionHandler
from src.oagi.types import Action, ActionType

def test_wait_with_default():
    """Test wait action with empty argument (uses default)"""
    print("Testing wait action with default duration...")
    handler = PyautoguiActionHandler()
    
    with patch("time.sleep") as mock_sleep:
        action = Action(type=ActionType.WAIT, argument="", count=1)
        handler([action])
        
        # Should use default 1.0 seconds
        mock_sleep.assert_called_once_with(1.0)
        print(f"✓ Default wait: {mock_sleep.call_args[0][0]} seconds")

def test_wait_with_custom_duration():
    """Test wait action with custom millisecond duration"""
    print("\nTesting wait action with custom durations...")
    handler = PyautoguiActionHandler()
    
    test_cases = [
        ("15000", 15.0, "15 seconds"),
        ("5000", 5.0, "5 seconds"),
        ("500", 0.5, "0.5 seconds"),
        ("100", 0.1, "0.1 seconds"),
    ]
    
    for arg, expected_seconds, description in test_cases:
        with patch("time.sleep") as mock_sleep:
            action = Action(type=ActionType.WAIT, argument=arg, count=1)
            handler([action])
            
            mock_sleep.assert_called_once_with(expected_seconds)
            print(f"✓ wait({arg}ms) = {expected_seconds} seconds ({description})")

def test_invalid_wait_argument():
    """Test wait action with invalid argument (fallback to default)"""
    print("\nTesting wait action with invalid argument...")
    handler = PyautoguiActionHandler()
    
    with patch("time.sleep") as mock_sleep:
        action = Action(type=ActionType.WAIT, argument="invalid", count=1)
        handler([action])
        
        # Should fall back to default 1.0 seconds
        mock_sleep.assert_called_once_with(1.0)
        print(f"✓ Invalid argument fallback: {mock_sleep.call_args[0][0]} seconds")

if __name__ == "__main__":
    print("=" * 60)
    print("Wait Action Fix Verification")
    print("=" * 60)
    
    test_wait_with_default()
    test_wait_with_custom_duration()
    test_invalid_wait_argument()
    
    print("\n" + "=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)
    print("\nThe wait action now properly:")
    print("1. Parses the argument as milliseconds")
    print("2. Converts to seconds for time.sleep()")
    print("3. Falls back to config default if argument is invalid or empty")
