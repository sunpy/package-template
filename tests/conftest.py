from pathlib import Path
from types import SimpleNamespace

import copier
import py  # noqa: F401
import pytest
import yaml

import tox  # noqa: F401
from tox.pytest import init_fixture  # noqa: F401

REPO_ROOT = Path(__file__).resolve().parent.parent


class Cookies:
    """
    Shim for the old pytest-cookies fixture, backed by the copier API.
    """

    def __init__(self, tmp_path_factory):
        self._tmp_path_factory = tmp_path_factory

    def bake(self, extra_context=None):
        dst = self._tmp_path_factory.mktemp("baked")
        copier.run_copy(
            str(REPO_ROOT),
            dst,
            data=extra_context or {},
            defaults=True,
            # The template runs a post-generation task
            unsafe=True,
        )
        context = yaml.safe_load((dst / ".copier-answers.yml").read_text())
        return SimpleNamespace(project_path=dst, context=context)


@pytest.fixture
def cookies(tmp_path_factory):
    return Cookies(tmp_path_factory)


@pytest.fixture(params=["bake_default", "bake_examples_compiled", "bake_examples"])
def cookiejar(request):
    """
    All the possible renders of the template.
    """
    return request.getfixturevalue(request.param)


@pytest.fixture(
    params=[
        "bake_default",
    ]
)
def cookiejar_no_examples(request):
    """
    Templates rendered without the examples
    """
    return request.getfixturevalue(request.param)


@pytest.fixture(
    params=[
        "bake_examples_compiled",
        "bake_examples",
        "bake_examples_compiled_dev_version",
        "bake_examples_url_extensions",
    ]
)
def cookiejar_examples(request):
    """
    Templates rendered with the examples
    """
    return request.getfixturevalue(request.param)


@pytest.fixture
def baked(request):
    """
    A specific render of the template
    """
    return request.getfixturevalue(request.param)


@pytest.fixture
def bake_default(cookies):
    """
    Render with the defaults.
    """
    return cookies.bake()


@pytest.fixture
def bake_examples(cookies):
    """
    Examples on.
    """
    return cookies.bake(
        extra_context={
            "package_name": "example-package",
            "module_name": "example_package",
            "include_example_code": True,
            "author_name": "test",
            "use_extended_ruff_linting": True,
            "issue_tracker_url": "https://github.com/sunpy/sunpy/issues",
            "matrix_room_id": "!example:matrix.org",
        }
    )


@pytest.fixture
def bake_examples_compiled(cookies):
    """
    Examples on.
    """
    return cookies.bake(
        extra_context={
            "include_example_code": True,
            "use_compiled_extensions": True,
            "author_name": "test",
            "use_extended_ruff_linting": False,
            "issue_tracker_url": "https://github.com/sunpy/sunpy/issues",
            "oldestdeps_uv_resolution": "lowest",
        }
    )


@pytest.fixture
def bake_examples_compiled_dev_version(cookies):
    """
    Examples on.
    """
    return cookies.bake(
        extra_context={
            "include_example_code": True,
            "use_compiled_extensions": True,
            "enable_dynamic_dev_versions": True,
            "author_name": "test",
            "include_cruft_update_github_workflow": True,
            "use_extended_ruff_linting": True,
            "download_url": "https://github.com/sunpy/sunpy/archive/master.zip",
            "issue_tracker_url": "https://github.com/sunpy/sunpy/issues",
            "extra_ci_jobs": "online,threading",
            "supported_python_versions": "3.12, 3.13, 3.14, 3.15",  # Want a test with more supported versions
        }
    )


@pytest.fixture
def bake_examples_url_extensions(cookies):
    """
    setting url parameters
    """
    return cookies.bake(
        extra_context={
            "author_name": "test",
            "include_example_code": True,
            "project_url": "https://sunpy.org",
            "github_repo": "sunpy/sunpy",
            "download_url": "https://github.com/sunpy/sunpy/archive/master.zip",
            "documentation_url": "https://sunpy.org/docs",
            "changelog_url": "https://sunpy.org/changelog",
            "issue_tracker_url": "https://github.com/sunpy/sunpy/issues",
            "include_cruft_update_github_workflow": True,
            "use_pat_in_cruft_update_workflow": True,
            "use_sunpy_pr_template": True,
        }
    )


def pytest_addoption(parser):
    # Add support for saving out rendered cookies to a specific location for inspection
    parser.addoption("--cookie-location", action="store", default=None)
