#!/usr/bin/env python3
"""
Task Automation Script using Selenium
=====================================

This script automates claiming tasks from a dashboard based on task type selection.
It is designed to run completely offline using a local test.html file.

Setup Instructions:
-------------------
1. Ensure Python 3.6+ is installed
2. Install required packages: pip install selenium
3. ChromeDriver must be available (already included in Docker container)
4. The test.html file must be in the same directory as this script

Usage:
------
Run the script and select a task type when prompted:
    python task_automation.py              # Visual mode (browser visible)
    python task_automation.py --headless   # Headless mode (no browser window)

The script will:
- Load the local test.html dashboard
- Iterate through task cards
- Check each task's type
- Claim the first matching task
- Play a notification sound on success
"""

import os
import sys
import time
import argparse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


# Default XPath expressions for locating elements
DEFAULT_XPATHS = {
    "XPATH_TASK_CARDS": "//div[@class='task-card']",
    "XPATH_TASK_TYPE": "//span[@id='task-type-element']",
    "XPATH_CLAIM_BUTTON": "//button[@id='claim-button']",
    "XPATH_SUCCESS_MESSAGE": "//div[@id='success-message']",
    "XPATH_BACK_BUTTON": "//button[@class='back-button']",
    "XPATH_DASHBOARD_VIEW": "//div[@id='dashboard-view']"
}

# Task type mapping (0–1 has no HTML equivalent - used for failure scenario)
TASK_TYPES = {
    "1": "Refactor Code",
    "2": "Create Code",
    "3": "0–1"
}


def print_setup_instructions():
    """Display setup instructions to the user."""
    print("=" * 60)
    print("       TASK AUTOMATION SCRIPT - SETUP INSTRUCTIONS")
    print("=" * 60)
    print()
    print("PREREQUISITES:")
    print("-" * 40)
    print("1. Python 3.6 or higher installed")
    print("2. Selenium package installed (pip install selenium)")
    print("3. ChromeDriver available in system PATH")
    print("4. test.html file present in the working directory (for Test mode)")
    print()
    print("ENVIRONMENT:")
    print("-" * 40)
    print("- Running in offline mode (no internet required)")
    print("- Using local test.html as the dashboard (for Test mode)")
    print("- Chrome browser runs in visual mode by default")
    print()
    print("AVAILABLE TASK TYPES:")
    print("-" * 40)
    for key, value in TASK_TYPES.items():
        note = " (no HTML equivalent - failure scenario)" if value == "0–1" else ""
        print(f"   {key}: {value}{note}")
    print()
    print("=" * 60)
    print()


def get_user_task_selection():
    """
    Prompt user to select a task type.
    
    Returns:
        str: The selected task type name
    """
    while True:
        print("Select the type of task you want to claim:")
        print("  1: Refactor Code")
        print("  2: Create Code")
        print("  3: 0–1 (failure scenario)")
        print()
        
        choice = input("Enter your choice (1, 2, or 3): ").strip()
        
        if choice in TASK_TYPES:
            selected_type = TASK_TYPES[choice]
            print()
            print(f"You selected: {selected_type}")
            print()
            return selected_type
        else:
            print()
            print("Invalid choice. Please enter 1, 2, or 3.")
            print()


def create_driver(headless=False):
    """
    Create and configure the Chrome WebDriver.
    
    Args:
        headless: If True, run browser in headless mode (no visible window)
        
    Returns:
        WebDriver: Configured Chrome WebDriver instance
    """
    options = Options()
    
    # Run in headless mode if specified (no visible browser window)
    if headless:
        options.add_argument('--headless')
    
    # Required for running in Docker/containerized environment
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    # Disable GPU hardware acceleration
    options.add_argument('--disable-gpu')
    
    # Set window size for consistent rendering
    options.add_argument('--window-size=1920,1080')
    
    # Disable logging
    options.add_argument('--log-level=3')
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    
    # Create the driver
    driver = webdriver.Chrome(options=options)
    
    return driver


def play_beep(duration=2):
    """
    Play a Windows terminal beep sound for the specified duration.
    
    Args:
        duration: Duration of the beep in seconds
    """
    print()
    print("🔔 Playing notification sound...")
    
    # Windows terminal beep using '\a' (BEL character)
    # Play a single continuous beep for the duration
    start_time = time.time()
    while time.time() - start_time < duration:
        sys.stdout.write('\a')
        sys.stdout.flush()
        time.sleep(0.5)  # Short interval between beeps
    
    print()


def configure_xpaths(xpaths):
    """
    Allow user to configure XPath expressions.
    
    Args:
        xpaths: Dictionary of current XPath values
        
    Returns:
        tuple: (updated XPath dictionary, completed boolean)
               completed is True if all XPaths were configured, False if interrupted
    """
    xpath_keys = [
        "XPATH_TASK_CARDS",
        "XPATH_TASK_TYPE", 
        "XPATH_CLAIM_BUTTON",
        "XPATH_SUCCESS_MESSAGE",
        "XPATH_BACK_BUTTON",
        "XPATH_DASHBOARD_VIEW"
    ]
    
    for i, key in enumerate(xpath_keys, 1):
        while True:
            print(f"\nUpdate {key} ({i}/6)")
            print(f"  Current: {xpaths[key]}")
            print("  1: Update this XPath")
            print("  2: Go to the main menu")
            
            choice = input("Enter your choice (1 or 2): ").strip()
            
            if choice == "1":
                new_xpath = input(f"Enter new XPath for {key}: ").strip()
                if new_xpath:
                    xpaths[key] = new_xpath
                    print(f"  ✓ {key} updated.")
                else:
                    print("  XPath cannot be empty. Keeping current value.")
                break
            elif choice == "2":
                return xpaths, False  # Interrupted
            else:
                print("Invalid choice. Please enter 1 or 2.")
    
    return xpaths, True  # Completed


def production_setup():
    """
    Workflow for production setup (Enter URL and XPaths).
    
    Returns:
        tuple: (URL, XPath configuration dictionary) or (None, None) to go back to main menu
    """
    while True:
        print("\n" + "=" * 60)
        print("PRODUCTION SETUP")
        print("=" * 60)
        print("  1: Enter a valid URL")
        print("  2: Go to the main menu")
        print()
        
        choice = input("Enter your choice (1 or 2): ").strip()
        
        if choice == "1":
            url = input("\nEnter the dashboard URL: ").strip()
            if not url:
                print("URL cannot be empty.")
                continue
            
            print(f"\nURL set to: {url}")
            print("\nNow configure XPath expressions:")
            print("-" * 40)
            
            # Start with default XPaths and let user configure
            xpaths = DEFAULT_XPATHS.copy()
            xpaths, completed = configure_xpaths(xpaths)
            
            if completed:
                print("\nConfiguration complete!")
                print("-" * 40)
                print(f"URL: {url}")
                for key, value in xpaths.items():
                    print(f"{key}: {value}")
                print("-" * 40)
                return url, xpaths
            else:
                print("\nConfiguration interrupted.")
                return None, None
            
        elif choice == "2":
            return None, None
        else:
            print("Invalid choice. Please enter 1 or 2.")


def main_menu():
    """
    Main menu for selecting between Test and Production modes.
    
    Returns:
        tuple: (URL, XPath configuration dictionary)
    """
    while True:
        print("\n" + "=" * 60)
        print("MAIN MENU")
        print("=" * 60)
        print("  1: Test (Use local test.html)")
        print("  2: Enter URL (Production setup)")
        print()
        
        choice = input("Enter your choice (1 or 2): ").strip()
        
        if choice == "1":
            html_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test.html")
            abs_path = os.path.abspath(html_file)
            url = f"file://{abs_path}"
            print(f"\nUsing local test file: {url}")
            return url, DEFAULT_XPATHS.copy()
            
        elif choice == "2":
            url, xpaths = production_setup()
            if url:
                return url, xpaths
            # If user chose to go back, loop to main menu
        else:
            print("Invalid choice. Please enter 1 or 2.")


def run_automation(headless=False):
    """
    Main automation function.
    
    Args:
        headless: If True, run browser in headless mode
    """
    # Display setup instructions
    print_setup_instructions()
    
    # Get URL and XPath configuration from main menu
    target_url, xpaths = main_menu()
    
    # Get user's task type selection
    selected_task_type = get_user_task_selection()
    
    print("Starting automation...")
    print("-" * 40)
    print()
    
    driver = None
    
    try:
        # Create WebDriver
        driver = create_driver(headless=headless)
        
        # Load the dashboard
        print(f"Loading dashboard from: {target_url}")
        driver.get(target_url)
        
        # Wait for dashboard to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, xpaths["XPATH_DASHBOARD_VIEW"]))
        )
        print("Dashboard loaded successfully.")
        print()
        
        # Get all task cards
        task_cards = driver.find_elements(By.XPATH, xpaths["XPATH_TASK_CARDS"])
        print(f"Found {len(task_cards)} task cards on the dashboard.")
        
        if not task_cards:
            print("No task cards found on the dashboard.")
            return
        
        print()
        print(f"Searching for tasks of type: {selected_task_type}")
        print("-" * 40)
        
        # Iterate through task cards
        for i in range(len(task_cards)):
            print(f"\nChecking task card {i + 1}...")
            
            # Re-find cards to avoid stale element reference
            task_cards = driver.find_elements(By.XPATH, xpaths["XPATH_TASK_CARDS"])
            task_cards[i].click()
            
            # Wait for task detail view to appear
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, xpaths["XPATH_TASK_TYPE"]))
            )
            
            # Get the task type
            task_type = driver.find_element(By.XPATH, xpaths["XPATH_TASK_TYPE"]).text.strip()
            print(f"  Task type found: {task_type}")
            
            # Check if it matches the selected type
            if task_type == selected_task_type:
                print(f"  ✓ Match found! Task type matches: {selected_task_type}")
                print()
                print("Attempting to claim task...")
                
                # Find and click the claim button
                claim_button = driver.find_element(By.XPATH, xpaths["XPATH_CLAIM_BUTTON"])
                claim_button.click()
                
                # Wait for success message to appear
                WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located((By.XPATH, xpaths["XPATH_SUCCESS_MESSAGE"]))
                )
                
                print("  ✓ Claim button clicked successfully!")
                print()
                
                # Play beep sound
                play_beep(2)
                
                print()
                print("=" * 60)
                print("  🎉 TASK SUCCESSFULLY CLAIMED! 🎉")
                print("=" * 60)
                print()
                print(f"  Task Type: {selected_task_type}")
                print(f"  Task Card: {i + 1}")
                print()
                
                # Stop automation
                return
            else:
                print(f"  ✗ No match. Looking for '{selected_task_type}'")
            
            # Go back to dashboard to check next card
            back_button = driver.find_element(By.XPATH, xpaths["XPATH_BACK_BUTTON"])
            back_button.click()
            
            # Wait for dashboard view to appear
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, xpaths["XPATH_DASHBOARD_VIEW"]))
            )
        
        print()
        print("-" * 40)
        print(f"No tasks found with type: {selected_task_type}")
        print("Automation completed.")
        
    except Exception as e:
        print(f"\nError during automation: {e}")
        
    finally:
        # Clean up
        if driver:
            print("\nClosing browser...")
            driver.quit()
            print("Browser closed.")


if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Task Automation Script')
    parser.add_argument('--headless', action='store_true', 
                        help='Run browser in headless mode (no visible window)')
    args = parser.parse_args()
    
    run_automation(headless=args.headless)
