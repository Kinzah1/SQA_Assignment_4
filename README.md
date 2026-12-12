
# SauceDemo Automated Testing - CI/CD Pipeline

## Project Overview
This project automates testing of the SauceDemo e-commerce website using Python, Selenium WebDriver, and Pytest.

It includes 15 independent automated test cases and a GitHub Actions CI/CD pipeline. Tests run automatically on every push to the main branch and pull requests targeting main.

## Technologies Used
- Python 3.12
- Selenium WebDriver
- Pytest
- Chrome Browser
- GitHub Actions
- GitHub Pages
- pytest-html

## Test Cases

| Test ID | Test Scenario |
|---|---|
| TC01 | Valid Login |
| TC02 | Invalid Login |
| TC03 | Product Display |
| TC04 | Remove Product from Cart |
| TC05 | Add Product to Cart |
| TC06 | Cart Navigation |
| TC07 | Logout |
| TC08 | Empty Username Validation |
| TC09 | Empty Password Validation |
| TC10 | Checkout Navigation |
| TC11 | Checkout Information |
| TC12 | Continue Shopping |
| TC13 | Product Sorting |
| TC14 | Checkout Overview |
| TC15 | Cancel Checkout |

## Installation and Setup

1. Clone the repository:

   `git clone https://github.com/Kinzah1/SQA_Assignment_4.git`

2. Open the project folder:

   `cd SQA_Assignment_4`

3. Create a virtual environment:

   `python -m venv venv`

4. Activate the environment:

   Windows:
   `venv\Scripts\activate`

5. Install dependencies:

   `pip install -r requirements.txt`

## Run Tests

Run all automated tests:

`pytest -v`

Generate HTML report:

`pytest -v --html=reports/report.html --self-contained-html`

## CI/CD Pipeline

GitHub Actions automatically:
1. Checks out the repository.
2. Sets up Python and Chrome.
3. Installs dependencies.
4. Runs all 15 automated tests.
5. Generates and uploads an HTML test report.
6. Deploys the report to GitHub Pages only when tests pass on pushes to main.

Pull requests targeting main run the test job but do not deploy.

## Test Report Website

https://kinzah1.github.io/SQA_Assignment_4/

## Validation Evidence

- Successful baseline commit: `22886bb037d1c34c145d1eb8330e840f308f79aa`
- Intentional failure: Test TC01 was modified to use an incorrect locator.
- Failure result: 1 failed, 14 passed.
- Deployment was skipped after test failure.
- Previous deployed baseline commit remained unchanged.
- Final successful restoration commit: `32fadfcedba1c7f7b5e6fdebdb9a27fb8e2b0903`

## Repository

https://github.com/Kinzah1/SQA_Assignment_4

## Conclusion

This project demonstrates automated software testing and CI/CD enforcement using GitHub Actions. Deployment takes place only after successful testing, preventing failed builds from replacing the previously deployed test report.

## CI/CD Execution Evidence

### Baseline Successful Run
https://github.com/Kinzah1/SQA_Assignment_4/actions/runs/48952871699

### Intentional Failure Run
https://github.com/Kinzah1/SQA_Assignment_4/actions/runs/48953389769

### Restored Successful Run
https://github.com/Kinzah1/SQA_Assignment_4/actions/runs/48954101946

### Pull Request Validation
https://github.com/Kinzah1/SQA_Assignment_4/pull/1

### Deployment Website
https://kinzah1.github.io/SQA_Assignment_4/
