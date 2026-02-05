SELECT to_tsquery('english', 'software & engineer');

SELECT
    p.id,
    p.first_name,
    p.last_name,
    p.job_title,
    a.street,
    a.zip,
    a.city,
    a.state,
    ts_rank(p.vector, query) AS rank
FROM
    to_tsquery(unaccent('josé') || ' & engineer') AS query,
    person AS p
JOIN
    address AS a ON a.person_id = p.id AND a.primary = true AND a.state = 'NJ'
WHERE
    p.vector @@ query
ORDER BY rank DESC;

SELECT * FROM skill WHERE skill.person_id = 6;

SELECT DISTINCT value FROM skill;

SELECT
    p.id,
    p.first_name,
    p.last_name,
    p.job_title
FROM
    person AS p
WHERE
    p.id IN (
        SELECT DISTINCT
            person_id
        FROM
            to_tsquery('software') AS query,
            skill
        WHERE vector @@ query);


SELECT
    p.id,
    p.first_name,
    p.last_name,
    p.job_title,
    string_agg(s.value, ', ' ORDER BY s.value) AS skills
FROM
    to_tsquery('software') AS query,
    person AS p
INNER JOIN
    skill AS s ON s.person_id = p.id
WHERE
    s.vector @@ query
GROUP BY 1;

SELECT string_agg(value, ', ' ORDER BY value) FROM skill GROUP BY person_id;

CREATE AGGREGATE tsvector_agg(tsvector) (
	STYPE = pg_catalog.tsvector,
	SFUNC = pg_catalog.tsvector_concat,
	INITCOND = ''
);

SELECT 
    tsvector_agg(vector) as vectors
FROM
    skill AS s
GROUP BY
    s.person_id;

SELECT
    -- ts_rank_cd(p.vector || s3.vectors, query) AS rank,
    CASE WHEN s3.vectors IS NULL THEN
        ts_rank_cd(p.vector, query)
    ELSE
        ts_rank_cd(p.vector || s3.vectors, query)
    END AS rank,
    p.id,
    p.first_name,
    p.last_name,
    p.job_title,
    s1.skills
FROM
    to_tsquery('jose') AS query,
    person AS p
LEFT JOIN (
    SELECT
        person_id,
        string_agg(value, ', ') AS skills
    FROM
        skill AS s0
    GROUP BY
        1
    ) AS s1 ON s1.person_id = p.id
LEFT JOIN (
    SELECT
        person_id,
        tsvector_agg(vector) AS vectors
    FROM
        skill AS s2
    GROUP BY
        1
    ) AS s3 ON s3.person_id = p.id
WHERE
    (s3.vectors is null and p.vector @@ query) or (s3.vectors is not null and p.vector || s3.vectors @@ query)
ORDER BY rank DESC;

SELECT * FROM person WHERE first_name = 'José';
SELECT vector FROM person WHERE first_name = 'José';
UPDATE person SET first_name = 'José' WHERE first_name = 'Jose';

--
-- 
--

DROP FUNCTION immutable_unaccent(regdictionary, text);

CREATE FUNCTION immutable_unaccent(regdictionary, text)
    RETURNS text
    LANGUAGE c IMMUTABLE PARALLEL SAFE STRICT AS
    '$libdir/unaccent', 'unaccent_dict';

SELECT immutable_unaccent('public.unaccent', 'José');

DROP FUNCTION person_vector(text, text, text);

CREATE FUNCTION person_vector(_fn text, _ln text, _jt text)
    RETURNS tsvector LANGUAGE SQL IMMUTABLE AS $$
    SELECT
        to_tsvector('english', immutable_unaccent('public.unaccent', _fn)) ||
        to_tsvector('english', immutable_unaccent('public.unaccent', _ln)) ||
        to_tsvector('english', immutable_unaccent('public.unaccent', _jt))
$$;

SELECT person_vector('José', 'Paumard', 'Software Engineer');

DROP FUNCTION skill_vector(text, text);

CREATE FUNCTION skill_vector(_v text, _fv text)
    RETURNS tsvector LANGUAGE SQL IMMUTABLE AS $$
    SELECT
        to_tsvector('english', immutable_unaccent('public.unaccent', _v)) ||
        to_tsvector('english', immutable_unaccent('public.unaccent', _fv))
$$;

SELECT * FROM person WHERE immutable_unaccent('public.unaccent', first_name) ILIKE immutable_unaccent('public.unaccent', '%josé%');
SELECT * FROM person WHERE immutable_unaccent('public.unaccent', last_name) ILIKE unaccent('%bart%');
SELECT * FROM person WHERE immutable_unaccent('public.unaccent', job_title) ILIKE unaccent('%develop%');


CREATE TABLE person (
    ...
    vector tsvector generated always as (person_vector(first_name, last_name, job_title)) stored
);

CREATE TABLE skill (
    ...
    vector tsvector generated always as (skill_vector(value, field_value)) stored
);

--

CREATE INDEX ix_person_first_name ON person USING gin (immutable_unaccent('public.unaccent', first_name) gin_trgm_ops);
DROP INDEX ix_person_first_name;

CREATE TEXT SEARCH DICTIONARY icims_synonyms (
    TEMPLATE = synonym,
    SYNONYMS = icims_synonyms
);

SELECT ts_lexize('icims_synonyms', 'engineer');

DROP TEXT SEARCH DICTIONARY icims_synonyms;

SELECT * FROM pg_available_extensions WHERE name ILIKE 'postgis%';

CREATE EXTENSION postgis;
CREATE EXTENSION fuzzystrmatch;
CREATE EXTENSION postgis_tiger_geocoder;
CREATE EXTENSION address_standardizer;

SELECT na.address, na.streetname,na.streettypeabbrev, na.zip
	FROM normalize_address('1 Devonshire Place, Boston, MA 02109') AS na;

SELECT * FROM normalize_address('1 Devonshire Place, Boston, MA 02109');

SELECT * FROM tiger.loader_platform;

SELECT count(*) FROM tiger_data.county_all;

SELECT
    first_name,
    last_name,
    job_title
FROM
    person
WHERE
    to_tsvector(unaccent(first_name)) @@ to_tsquery(unaccent('José'));


SELECT to_tsvector('The quick brown fox jumps over the lazy dog');

SELECT to_tsvector('developers are lazy');

SELECT to_tsvector('The quick brown fox jumps over the lazy dog') || to_tsvector('developers are lazy');


SELECT
	CASE WHEN s1.vectors IS NULL THEN
		ts_rank_cd(p.vector, query)
	ELSE
		ts_rank_cd(p.vector || s1.vectors, query)
	END AS rank,
	p.id,
	p.first_name,
	p.last_name,
	p.email,
	p.job_title,
	s1.skills
FROM
	to_tsquery(immutable_unaccent('public.unaccent', 'dan & basic <-> skills')) as query,
	person AS p
LEFT JOIN (
	SELECT
		person_id,
		string_agg(value, ', ') AS skills,
		tsvector_agg(vector) AS vectors
	FROM
		skill AS s0
	GROUP BY
		1
	) AS s1 ON s1.person_id = p.id
WHERE
	(s1.vectors IS NULL AND p.vector @@ query) OR (s1.vectors IS NOT NULL AND p.vector || s1.vectors @@ query)
ORDER BY rank DESC;

SELECT
	p.id,
	p.first_name,
	p.last_name,
	p.email,
	p.job_title,
	s1.skills
FROM
	person AS p
LEFT JOIN (
	SELECT
		person_id,
		string_agg(value, ', ') AS skills
	FROM
		skill AS s0
	GROUP BY
		1
	) AS s1 ON s1.person_id = p.id
WHERE
	word_similarity(p.first_name, :first_name) >= 0.5





CREATE INDEX ix_person_vector ON public.person USING gin (vector);

CREATE INDEX ix_person_first_name ON person USING gin (immutable_unaccent('public.unaccent', {column_name}) gin_trgm_ops);