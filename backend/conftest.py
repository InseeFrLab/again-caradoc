"""Fixtures that every back-end test needs.

pytest gives the fixtures of a 'conftest.py' to every test in its folder and in the folders below. This file sits in
'backend/', the first folder above the tests of every package. So it holds only what every package uses.

What only some packages use does not go here. For example, only the packages that test an API need a client for it.
So the code that opens that client lives in the 'caradoc-testing' library, and each of those packages has its own
'api_client' fixture, which calls it.
"""

import pytest


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    """Tell AnyIO's pytest plugin to run the async tests and fixtures on asyncio.

    AnyIO has no event loop of its own: it works on top of asyncio or of trio, another async library. So its
    plugin reads this fixture to know which of the two runs the tests. Our services run on asyncio. The plugin's
    own version of this fixture would also run every test a second time on trio, if trio were installed.

    The scope is 'session' because an async fixture needs this fixture, and a fixture can only use a fixture
    with the same scope or a wider one. So an async fixture that lasts the whole run, such as a database
    connection pool, needs it at 'session'.

    The event loop depends on those fixtures. While every async fixture has the scope 'function', each test gets
    its own event loop, closed when the test ends. From the first async fixture with a wider scope, the tests
    share one event loop for as long as that fixture lives.
    """
    return "asyncio"
