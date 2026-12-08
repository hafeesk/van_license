import re

from setuptools import find_packages, setup

with open("requirements.txt") as f:
    install_requires = [line.strip() for line in f if line.strip() and not line.startswith("#")]

with open("van_license/__init__.py") as f:
    version = re.search(r"__version__\s*=\s*[\"']([^\"']+)[\"']", f.read()).group(1)

setup(
    name="van_license",
    version=version,
    description="Licence server for the Van Sales app (Frappe v14 / v15 / v16)",
    author="VKR",
    author_email="admin@example.com",
    packages=find_packages(),
    zip_safe=False,
    include_package_data=True,
    install_requires=install_requires,
)
