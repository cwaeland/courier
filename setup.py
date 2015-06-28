try:
    from setuptools import setup
except ImportError:
    from distutils.core import setup

setup(
    name='Courier',
    version='0.1.0',
    author='Cameron Waeland',
    author_email='cameron@waeland.com',
    packages=[
        'courier'
    ],
    url='http://pypi.python.org/pypi/courier/',
    license='LICENSE.md',
    description='Package based routing framework.',
    long_description=open('README.md').read(),
    install_requires=[
        "selector==0.10.1",
        "voluptuous==0.8.5",
        "itsdangerous==0.24"
    ],
    setup_requires=[
        "selector==0.10.1",
        "voluptuous==0.8.5",
        "itsdangerous==0.24"
    ],
    tests_require=[
        "selector==0.10.1",
        "voluptuous==0.8.5",
        "itsdangerous==0.24"
    ]
)
