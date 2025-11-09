Feature: Browser Test Functionality
    As a user
    I want to verify browser automation is working
    So that I can build more complex tests

    Scenario: Basic Browser Test
        Given I am on the Python website
        When I look at the page title
        Then I should see Python in the title

    Scenario: Search Results Stats
        Given I am on Google's homepage
        When I search for JCI
        Then I should see search results count