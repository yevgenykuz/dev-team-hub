Dev Team Hub - A basic website for development teams
####################################################

The site is meant to bridge between a development team that develops internal products for its company,
and the users of those products.

The site contains 3 basic sections - news, wiki and forum. Read more about them below.


.. class:: no-web

    .. image:: https://user-images.githubusercontent.com/19968607/38177374-fbe48382-3608-11e8-9fb3-64a46982b953.gif
        :alt: Dev Team Hub demo
        :width: 100%
        :align: center


.. class:: no-web no-pdf

|tests|

-----


.. contents::

.. section-numbering::



Features
========

* **News section** - contains announcements from the development team (release notes, infrastructure maintenance and
  changes, important updates, etc.). Articles are filtered by tags
* **Wiki section** - the knowledge base of the development team and its products (product information, infrastructure
  information, development guidelines, etc.). Entries can share common "custom fields" to reduce copy-paste clutter
* **Forum section** - a public place to discuss and ask questions (support, product suggestions, development flow
  suggestions, etc.)
* **Account page** - contains "favorite wiki entries" and "posts opened by me"
* **Basic search** - performs full text search on wiki entries, news articles, and forum topics
* **On the fly site configuration** - site name, custom links drop-down, and current product version can be changed
  without accessing source files

Deployment (as a development server)
====================================

This project requires:

* Python 3.12 or newer
* Docker (with Docker Compose), to run the PostgreSQL database. PostgreSQL is needed for full text search, and you
  don't have to install it on your machine
* Everything in `requirements.txt <https://github.com/yevgenykuz/dev-team-hub/blob/main/requirements.txt>`_

Clone the source code
---------------------

.. code-block:: bash

    git clone https://github.com/yevgenykuz/dev-team-hub.git
    cd dev-team-hub

Start the database
------------------

``compose.yaml`` runs PostgreSQL in a container, listening on ``127.0.0.1:5433``. Its data is kept in a Docker volume:

.. code-block:: bash

    docker compose up -d --wait
    # stop it with "docker compose down" (add "-v" to also delete the data)

Configure your project
----------------------

| This project uses `python-decouple <https://pypi.org/project/python-decouple/>`_ and
  `dj-database-url <https://pypi.org/project/dj-database-url/>`_ to organize django settings.
| Copy ``.env.example`` to ``.env``. Its database settings match ``compose.yaml``. Set your own ``SECRET_KEY``:

.. code-block:: bash

    cp .env.example .env
    # generate a secret key and paste it into .env:
    python3 -c "import secrets; print(secrets.token_urlsafe(50))"

Install the dependencies
------------------------

Dependencies are pinned with SHA-256 hashes, so pip refuses any package file that doesn't match:

.. code-block:: bash

    python3 -m venv .venv
    source .venv/bin/activate
    pip install --require-hashes -r requirements.txt -r requirements-dev.txt

To add or upgrade a dependency, edit ``requirements.in`` (or ``requirements-dev.in``) and regenerate the pinned file
with the command at the top of that file.

Run it as a Django server
-------------------------

.. code-block:: bash

    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Run the tests
-------------

With the database container running:

.. code-block:: bash

    coverage run manage.py test
    coverage report

The same tests run on every push and pull request with GitHub Actions.

Meta
====

Authors
-------

`yevgenykuz <https://github.com/yevgenykuz>`_

License
-------

`MIT License <https://github.com/yevgenykuz/dev-team-hub/blob/main/LICENSE>`_

-----


.. |tests| image:: https://github.com/yevgenykuz/dev-team-hub/actions/workflows/tests.yml/badge.svg?branch=main
    :target: https://github.com/yevgenykuz/dev-team-hub/actions/workflows/tests.yml
    :alt: Tests
