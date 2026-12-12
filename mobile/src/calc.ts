// Subjects that get the JAMB on-screen calculator — the same list the school
// website uses (utils/mock_jamb_sitting.py). The API also marks each question
// with `calc`; this list covers offline sets saved before it did.
const CALC = new Set([
  'mathematics', 'furthermathematics', 'physics', 'chemistry', 'economics',
  'accounting', 'accounts', 'principlesofaccounts', 'financialaccounting', 'geography',
]);
export function isCalcSubject(name?: string | null) {
  return !!name && CALC.has(name.toLowerCase().replace(/[^a-z0-9]/g, ''));
}
