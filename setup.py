try:
    from setuptools import setup, find_packages
except ImportError:
    from distutils.core import setup

setup(
    name='Courier',
    version='0.2.0',
    author='Cameron Waeland',
    author_email='cameron@waeland.com',
    packages=find_packages(),
    url='http://pypi.python.org/pypi/courier/',
    license='LICENSE.md',
    description='Package based routing framework.',
    long_description=open('README.md').read(),
    long_description_content_type='text/markdown',
    python_requires='>=3.8',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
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
