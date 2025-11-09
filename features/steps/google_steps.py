from behave import given, when, then
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

@given('I am on the Python website')
def step_impl(context):
    context.driver = webdriver.Chrome()
    context.driver.get("https://www.python.org")

@when('I look at the page title')
def step_impl(context):
    context.title = context.driver.title

@then('I should see Python in the title')
def step_impl(context):
    # Just assert here; do not quit the driver — `after_scenario` will handle cleanup
    assert "Python" in context.title

@given('I am on Google\'s homepage')
def step_impl(context):
    context.driver = webdriver.Chrome()
    context.driver.get("https://www.johnsoncontrols.com/")

@when('I search for JCI')
def step_impl(context):
    context.title = context.driver.title
    

@then('I should see search results count')
def step_impl(context):
 assert "Johnson Controls | Johnson Controls" in context.title
