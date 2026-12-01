-- 1527. Patients With a Condition
-- Pattern: match a code at the start of the string or at the start of any later word.
SELECT patient_id, patient_name, conditions
FROM Patients
WHERE conditions LIKE 'DIAB1%' OR conditions LIKE '% DIAB1%';
