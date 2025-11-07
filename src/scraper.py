import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def badoo_login_and_scrape(email, password):
    from twocaptcha import TwoCaptcha

    api_key = "c1f41f9edead3997c405c3a31d00687c"
    solver = TwoCaptcha(api_key)
    import json

    # Proxy details
    proxy_host = 'aus.360s5.com'
    proxy_port = 3600
    proxy_user = 'oleksandr-zone-custom-sessid-D0gVdfqZ'
    proxy_pass = 'Oleksandr123'

    # Set up Selenium WebDriver (Chrome) with proxy
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Run in headless mode
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')

    # Set proxy with authentication using Chrome extension workaround
    from selenium.webdriver.chrome.service import Service
    import zipfile
    import tempfile
    import shutil

    # Create a Chrome extension to handle proxy authentication
    manifest_json = '''{
        "version": "1.0.0",
        "manifest_version": 2,
        "name": "Chrome Proxy",
        "permissions": [
            "proxy",
            "tabs",
            "unlimitedStorage",
            "storage",
            "<all_urls>",
            "webRequest",
            "webRequestBlocking"
        ],
        "background": {
            "scripts": ["background.js"]
        },
        "minimum_chrome_version":"22.0.0"
    }'''

    background_js = f'''
var config = {{
        mode: "fixed_servers",
        rules: {{
          singleProxy: {{
            scheme: "http",
            host: "{proxy_host}",
            port: parseInt({proxy_port})
          }},
          bypassList: ["localhost"]
        }}
      }};

chrome.proxy.settings.set({{value: config, scope: "regular"}}, function() {{}});

function callbackFn(details) {{
    return {{
        authCredentials: {{
            username: "{proxy_user}",
            password: "{proxy_pass}"
        }}
    }};
}}

chrome.webRequest.onAuthRequired.addListener(
    callbackFn,
    {{urls: ["<all_urls>"]}},
    ['blocking']
);
'''

    # Create temp directory for extension
    pluginfile = tempfile.mkdtemp()
    with open(os.path.join(pluginfile, 'manifest.json'), 'w') as f:
        f.write(manifest_json)
    with open(os.path.join(pluginfile, 'background.js'), 'w') as f:
        f.write(background_js)

    chrome_options.add_argument(f'--load-extension={pluginfile}')

    driver = webdriver.Chrome(options=chrome_options)

    try:

        driver.get('https://badoo.com/signin/')
        print('Navigated to Badoo login page.')

        # Click 'Continue with email' button if present

        try:
            continue_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Continue with email') or contains(., 'Sign in with email') or contains(@data-qa, 'continue-with-email')]"))
            )
            continue_btn.click()
            print("Clicked 'Continue with email'.")
            # Take a screenshot after clicking 'Continue with email'
            screenshot_path = os.path.join(os.getcwd(), 'output', 'after_continue_with_email.png')
            driver.save_screenshot(screenshot_path)
            print(f"Screenshot after 'Continue with email' saved to {screenshot_path}")
        except Exception as e:
            print("Could not find or click 'Continue with email' button:", e)

        # Wait for email input and enter email (try multiple selectors)
        try:
            # Try the provided selector first
            email_input = None
            try:
                email_input_div = WebDriverWait(driver, 8).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '#page-container > div > div > div.csms-screen__block.csms-screen__block--hpadded.csms-screen__block--vpadded.csms-screen__block--align-top > form > span:nth-child(3) > div > div.csms-text-field.csms-text-field--email.csms-text-field--dir-auto'))
                )
                # Find the input inside this div
                email_input = email_input_div.find_element(By.TAG_NAME, 'input')
                print('Found email input using provided selector.')
            except Exception:
                # Fallback to previous selectors
                for selector in [
                    (By.NAME, 'email'),
                    (By.ID, 'email'),
                    (By.CSS_SELECTOR, 'input[type="email"]'),
                    (By.XPATH, "//input[contains(@placeholder, 'email') or contains(@aria-label, 'email') or contains(@name, 'email') or contains(@id, 'email')]")
                ]:
                    try:
                        email_input = WebDriverWait(driver, 5).until(
                            EC.presence_of_element_located(selector)
                        )
                        print(f'Found email input using fallback selector: {selector}')
                        break
                    except Exception:
                        continue
            if email_input is None:
                raise Exception('Email input field not found with any selector.')
            email_input.clear()
            email_input.send_keys(email)
            print('Filled email field.')
            # Click next/submit if needed
            try:
                next_btn = driver.find_element(By.XPATH, "//button[@type='submit' or contains(., 'Next') or contains(., 'Continue')]")
                next_btn.click()
                print('Clicked next/submit after email.')
            except Exception:
                print('No next/submit button found after email, may proceed automatically.')

            # Wait for possible modal and click 'No, Thanks'
            try:
                modal_div = WebDriverWait(driver, 8).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '#app-root > div > div.modal-container > div > div > div > div.csms-modal__content.csms-modal__content--bottom-drawer.csms-modal__content--background-white.csms-modal__content--visible > div'))
                )
                # Try to find and click the 'No, Thanks' button inside the modal
                no_thanks_btn = modal_div.find_element(By.XPATH, ".//button[contains(., 'No, Thanks') or contains(., 'No thanks') or contains(., 'No')]" )
                no_thanks_btn.click()
                print("Clicked 'No, Thanks' on modal.")
            except Exception as e:
                print("No modal or 'No, Thanks' button found after email submit:", e)

            # Take a screenshot after modal step
            screenshot_path = os.path.join(os.getcwd(), 'output', 'after_modal.png')
            driver.save_screenshot(screenshot_path)
            print(f"Screenshot after modal step saved to {screenshot_path}")
        except Exception as e:
            print('Could not fill email or click next:', e)

        # Wait for OTP input using provided selector
        try:
            otp_div = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '#page-container > div > div > div.csms-screen__block.csms-screen__block--hpadded.csms-screen__block--vpadded.csms-screen__block--align-top > form > div.csms-form-control'))
            )
            otp_input = otp_div.find_element(By.TAG_NAME, 'input')
            print('OTP input detected. Please provide the OTP sent to your email.')
            otp = input('Enter OTP: ')
            otp_input.send_keys(otp)
            print('Entered OTP.')
            # Try to click the Continue button after OTP
            try:
                continue_btn = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Continue') or @type='submit']"))
                )
                continue_btn.click()
                print("Clicked 'Continue' button after OTP.")
            except Exception as e:
                print("Could not find or click 'Continue' button after OTP, trying Enter key.", e)
                otp_input.send_keys(Keys.RETURN)
            print('Submitted OTP.')
            time.sleep(5)

            # Check for captcha after OTP
            try:
                captcha_div = WebDriverWait(driver, 8).until(
                    EC.presence_of_element_located((By.XPATH, "//h2[contains(text(), 'Security check')]/.."))
                )
                print('Captcha detected.')
                # Find captcha image and input
                captcha_img = captcha_div.find_element(By.TAG_NAME, 'img')
                captcha_src = captcha_img.get_attribute('src')
                # Download captcha image
                import requests
                img_data = requests.get(captcha_src).content
                captcha_img_path = os.path.join(os.getcwd(), 'output', 'captcha.png')
                with open(captcha_img_path, 'wb') as f:
                    f.write(img_data)
                print(f'Captcha image saved to {captcha_img_path}')
                # Solve captcha using 2Captcha
                result = solver.normal(captcha_img_path)
                captcha_code = result['code'] if 'code' in result else result['text']
                print(f'Captcha solution: {captcha_code}')
                # Fill captcha input and click confirm
                captcha_input = captcha_div.find_element(By.XPATH, ".//input[@type='text']")
                captcha_input.send_keys(captcha_code)
                confirm_btn = captcha_div.find_element(By.XPATH, ".//button[contains(., 'Confirm')]")
                confirm_btn.click()
                print('Submitted captcha and clicked Confirm.')
                time.sleep(3)
            except Exception as e:
                print('No captcha detected after OTP or failed to solve:', e)
            # Always take screenshot after OTP/captcha step
            screenshot_path = os.path.join(os.getcwd(), 'output', 'after_otp_captcha.png')
            try:
                driver.save_screenshot(screenshot_path)
                print(f'Screenshot after OTP/captcha saved to {screenshot_path}')
            except Exception as e:
                print(f'Failed to save screenshot after OTP/captcha: {e}')
            # Wait for a few seconds to allow page transition after OTP
            time.sleep(5)
            # Always take screenshot after OTP submission
            screenshot_path = os.path.join(os.getcwd(), 'output', 'after_otp_passkey.png')
            try:
                driver.save_screenshot(screenshot_path)
                print(f'Screenshot after OTP/passkey saved to {screenshot_path}')
            except Exception as e:
                print(f'Failed to save screenshot after OTP/passkey: {e}')
        except Exception as e:
            print('No OTP input detected, proceeding...', e)

        # Wait for password input and enter password if required
        try:
            password_input = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, 'password'))
            )
            password_input.send_keys(password)
            password_input.send_keys(Keys.RETURN)
            print('Submitted password.')
        except Exception:
            print('No password input detected, proceeding...')

            # Handle 'Do you want to create a passkey?' modal
            try:
                passkey_modal = WebDriverWait(driver, 8).until(
                    EC.presence_of_element_located((By.XPATH, "//h2[contains(text(), 'Do you want to create a passkey?')]"))
                )
                not_now_btn = driver.find_element(By.XPATH, "//button[contains(., 'Not Now') or contains(., 'Not now')]")
                not_now_btn.click()
                print("Clicked 'Not Now' on passkey modal.")
                screenshot_path = os.path.join(os.getcwd(), 'output', 'after_passkey_modal.png')
                driver.save_screenshot(screenshot_path)
                print(f"Screenshot after passkey modal saved to {screenshot_path}")
            except Exception:
                print("Passkey modal not shown, continuing to Encounters tab.")
        # Check for login success before navigating to Encounters page
        try:
            # Wait for a user-specific element that only appears after login
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'nav, [data-qa="profile"] , [data-qa="header-profile"]'))
            )
            print('Login confirmed by user-specific element.')
            driver.get('https://us1.badoo.com/en-us/encounters')
            print('Navigated directly to Encounters page.')
            # Wait for Encounters card to load
            screenshot_path = os.path.join('output', 'after_encounters.png')
            card = None
            selectors = [
                'div[aria-label="Encounters"]',
                'div[class*="encounters"]',
                'div[data-qa*="encounters"]',
                'div[class*="card"]',
                'div[class*="profile"]'
            ]
            for selector in selectors:
                try:
                    card = WebDriverWait(driver, 30).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    print(f'Encounters card found with selector: {selector}')
                    break
                except Exception:
                    continue
            driver.save_screenshot(screenshot_path)
            print(f'Screenshot after Encounters tab saved to {screenshot_path}')
            if card is None:
                print('No Encounters card found with any selector.')
                return

            # Scrape details from each profile card, scroll and repeat
            profiles = []
            for i in range(20):  # Scrape up to 20 profiles as a demo
                try:
                    # Scroll to bottom to load all details
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    # Extract profile details
                    profile_data = {}
                    # Name and age
                    try:
                        name_elem = driver.find_element(By.CSS_SELECTOR, 'div.profile-card-full__top-line span')
                        profile_data['name_age'] = name_elem.text.strip()
                    except Exception:
                        profile_data['name_age'] = ''
                    # Status (e.g., Just joined)
                    try:
                        status_elem = driver.find_element(By.CSS_SELECTOR, 'div.profile-card-full__top-line div[role="status"]')
                        profile_data['status'] = status_elem.text.strip()
                    except Exception:
                        profile_data['status'] = ''
                    # Image
                    try:
                        img_elem = driver.find_element(By.CSS_SELECTOR, 'div.profile-card-full__photo img')
                        profile_data['image_url'] = img_elem.get_attribute('src')
                    except Exception:
                        profile_data['image_url'] = ''
                    # Additional details (location, description, etc.)
                    try:
                        desc_elem = driver.find_element(By.CSS_SELECTOR, 'div.profile-card-full__description')
                        profile_data['description'] = desc_elem.text.strip()
                    except Exception:
                        profile_data['description'] = ''
                    try:
                        location_elem = driver.find_element(By.CSS_SELECTOR, 'div.profile-card-full__location')
                        profile_data['location'] = location_elem.text.strip()
                    except Exception:
                        profile_data['location'] = ''
                    profiles.append(profile_data)
                    print(f"Scraped: {profile_data}")
                    # Click cross button to go to next profile
                    try:
                        cross_btn = driver.find_element(By.CSS_SELECTOR, '#page-container > div > div > div.csms-screen__block.csms-screen__block--align-stretch > div:nth-child(2) > div > div > div.profile-card-full__bottom-line > div > div > div:nth-child(2) > div > button > span > svg')
                        cross_btn.click()
                        # Wait for new profile to load
                        WebDriverWait(driver, 10).until(EC.staleness_of(name_elem))
                    except Exception as e:
                        print('Could not go to next profile:', e)
                        break
                except Exception as e:
                    print('Error scraping profile:', e)
                    break
            # Save to JSON file
            output_path = os.path.join('output', 'encounters.json')
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(profiles, f, ensure_ascii=False, indent=2)
            print(f'Scraped {len(profiles)} profiles. Data saved to {output_path}')
        except Exception as e:
            print('Login not confirmed:', e)

        # Removed navigation to profile and outdated profile name scraping. Only Encounters card scraping is used.

        # You can add more scraping logic here

    except Exception as e:
        print('Error during login or scraping:', e)
        # Take a screenshot for debugging
        screenshot_path = os.path.join(os.getcwd(), 'output', 'selenium_error.png')
        try:
            driver.save_screenshot(screenshot_path)
            print(f'Screenshot saved to {screenshot_path}')
        except Exception as ss_e:
            print(f'Failed to save screenshot: {ss_e}')
    finally:
        driver.quit()
        # Clean up temp extension directory
        shutil.rmtree(pluginfile)

def main():
    print("Badoo Data Scraper (Selenium) initialized.")
    email = input("Enter your Badoo email: ")
    password = input("Enter your Badoo password: ")
    badoo_login_and_scrape(email, password)

if __name__ == "__main__":
    main()
