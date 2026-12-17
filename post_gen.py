#!/usr/bin/env python
"""
Post-generation cleanup for projects rendered from the sunpy package template.

Run by copier as a task, with the working directory set to the generated
project root. Reads the answers from .copier-answers.yml.
"""
import os
import shutil
from pathlib import Path

import yaml

PROJECT_DIRECTORY = Path.cwd()
LICENSE_FILES = {"BSD 3-Clause": 'BSD3.rst',
                 "GNU GPL v3+": 'GPLv3.rst',
                 "Apache Software License 2.0": 'APACHE2.rst',
                 "BSD 2-Clause": 'BSD2.rst'}


def remove_file(filepath):
    os.remove(PROJECT_DIRECTORY / filepath)


def remove_dir(filepath):
    shutil.rmtree(PROJECT_DIRECTORY / filepath)


def process_license(license_name):
    if license_name in LICENSE_FILES:
        shutil.copyfile(PROJECT_DIRECTORY / 'licenses' / LICENSE_FILES[license_name],
                        PROJECT_DIRECTORY / 'licenses' / 'LICENSE.rst')

    if license_name != "Other":
        for license_file in LICENSE_FILES.values():
            os.remove(PROJECT_DIRECTORY / 'licenses' / license_file)


def process_version(enable_dynamic_dev_versions):
    if not enable_dynamic_dev_versions:
        remove_dir(Path(module_name) / '_dev')
        remove_file(Path(module_name) / 'version.py')


def process_github_workflow(include_cruft_update_github_workflow):
    if not include_cruft_update_github_workflow:
        remove_file(Path('.github') / 'workflows' / 'sub_package_update.yml')


def process_sunpy_pr_template(use_sunpy_pr_template):
    if not use_sunpy_pr_template:
        remove_file(Path('.github') / 'PULL_REQUEST_TEMPLATE.md')


if __name__ == '__main__':
    answers = yaml.safe_load((PROJECT_DIRECTORY / '.copier-answers.yml').read_text())
    module_name = answers['module_name']

    process_license(answers['license'])
    process_version(answers['enable_dynamic_dev_versions'])
    process_github_workflow(answers['include_cruft_update_github_workflow'])
    process_sunpy_pr_template(answers['use_sunpy_pr_template'])

    include_examples = answers['include_example_code']
    use_compiled = answers['use_compiled_extensions']

    if not (include_examples and use_compiled):
        remove_file(Path(module_name) / 'example_c.pyx')

    if not include_examples:
        print("Removing examples")
        remove_dir(Path(module_name) / 'example_subpkg/')
        remove_file(Path(module_name) / 'example_mod.py')
        remove_file(Path(module_name) / 'tests' / 'test_example.py')
        remove_file(Path(module_name) / 'data/__init__.py')
        remove_file(Path(module_name) / 'data/test.toml')
        remove_file(Path(module_name) / 'data/test.yml')
