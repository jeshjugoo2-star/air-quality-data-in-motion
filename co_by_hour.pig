readings = LOAD 'pig_co_input.tsv'
    USING PigStorage('\t') AS (event_hour:int, co:double);

by_hour = GROUP readings BY event_hour;
stats = FOREACH by_hour GENERATE
    group AS event_hour,
    COUNT(readings) AS valid_count,
    AVG(readings.co) AS mean_co;

sorted_stats = ORDER stats BY event_hour;
STORE sorted_stats INTO 'pig_co_results' USING PigStorage('\t');