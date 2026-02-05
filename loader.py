"""
Copyright (C) 2024, iCIMS, Inc.

*** Do not distribute. ***
"""

from datetime import datetime
from os import getenv
from typing import Any, List

from ats import Client
from faker import Faker
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from models import *


def search_people_ids(client: Client) -> List[int]:
    """Searches for all people.

    Parameters
    ----------
    client : Client
        The ATS API client.

    Returns
    -------
    list[int]
        The people ids.
    """
    print('searching for people...')
    filters = None
    person_id = None
    person_ids: List[int] = []
    while True:
        results = client.search('people', filters=filters)
        search_results = results['searchResults']
        if len(search_results) == 0:
            break
        for search_result in search_results:
            person_id = search_result['id']
            person_ids.append(person_id)
        if person_id is not None:
            filters = {
                'filters': [
                    {
                        'name': 'person.id',
                        'value': [f'{person_id}'],
                        'operator': '>',
                    }
                ]
            }
    return person_ids


def get_person(client: Client, person_id: int) -> dict[str, Any]:
    """Gets the person with the specified person id.

    Parameters
    ----------
    client : Client
        The ATS API client.
    person_id : int
        The person id.

    Returns
    -------
    dict[str, Any]
        The result.
    """
    fields = [
        'firstname',
        'lastname',
        'email',
        'phones',
        'addresses',
        'jobtitle',
        'workexperience',
        'skillset',
    ]
    return client.get_person(person_id, fields=fields)


def main():
    token = getenv('ATS_TOKEN')
    print(token)
    if token is None:
        print('Environment variable "ATS_TOKEN" not set')
        exit(1)
    customer: str | int | None = getenv('ATS_CUSTOMER')
    print(customer)
    if customer is None:
        print('Environment variable "ATS_CUSTOMER" not set')
        exit(1)
    try:
        customer = int(customer)
    except ValueError:
        print(f'Customer "{customer}" is not a valid integer')
        exit(1)
    engine = create_engine('postgresql+psycopg://phagel@localhost/phagel')
    client = Client(token, customer)
    fake = Faker()
    print('loading people...')
    with Session(engine) as session:
        person_ids = search_people_ids(client)
        print(person_ids)
        count = 0
        for person_id in person_ids:
            result = get_person(client, person_id)
            first_name = result['firstname'] if 'firstname' in result else fake.first_name()
            last_name = result['lastname'] if 'lastname' in result else fake.last_name()
            print(f'{first_name} {last_name}')
            if 'email' in result:
                email = result['email']
            else:
                email = f'{first_name.lower()}.{last_name.lower()}@{fake.email().split('@')[1]}'
            job_title = result['jobtitle'] if 'jobtitle' in result else fake.job()
            person = Person(
                created_at=datetime.now(),
                first_name=first_name,
                last_name=last_name,
                email=email,
                job_title=job_title,
            )
            _addresses = result['addresses'] if 'addresses' in result else []
            for _address in _addresses:
                type = _address['addresstype']['value']
                street = _address['addressstreet1'] if 'addressstreet1' in _address else fake.street_address()
                zip = _address['addresszip'] if 'addresszip' in _address else fake.postcode()
                city = _address['addresscity'] if 'addresscity' in _address else fake.city()
                state = _address['addressstate']['abbrev'] if 'addressstate' in _address else 'NJ'
                primary = _address['primary'] if 'primary' in _address else True
                address = Address(
                    created_at=datetime.now(),
                    type=type,
                    street=street,
                    zip=zip,
                    city=city,
                    state=state,
                    primary=primary,
                )
                person.addresses.append(address)
            _phones = result['phones'] if 'phones' in result else []
            for _phone in _phones:
                type = _phone['phonetype']['value'] if 'phonetype' in _phone else 'Home'
                number = _phone['phonenumber'] if 'phonenumber' in _phone else fake.phone_number()
                primary = _phone['primary'] if 'primary' in _phone else True
                phone = Phone(
                    created_at=datetime.now(),
                    type=type,
                    number=number,
                    primary=primary,
                )
                person.phones.append(phone)
            _work_experiences = result['workexperience'] if 'workexperience' in result else []
            for _work_experience in _work_experiences:
                employer = _work_experience['workemployer'] if 'workemployer' in _work_experience else fake.company()
                work_experience = WorkExperience(
                    created_at=datetime.now(),
                    employer=employer,
                )
                person.work_experiences.append(work_experience)
            session.add(person)
            _skills = result['skillset'] if 'skillset' in result else []
            for _skill in _skills:
                value = _skill['skill']['value']
                formatted_value = _skill['skill']['formattedvalue']
                skill = Skill(
                    created_at=datetime.now(),
                    value=value,
                    formatted_value=formatted_value,
                )
                person.skills.append(skill)
            count += 1
            if count % 10 == 0:
                print('committing...')
                session.commit()
        print('committing...')
        session.commit()


if __name__ == '__main__':
    main()
