// Website paths → the app screen that shows them. openUrl() looks links up
// here (path plus query), so links inside pages open natively.
import { registerRoutes } from './site';

registerRoutes([
  // term results
  [/^\/subjects\/workflow(\?|$)/, 'ResultsWorkflow'],
  [/^\/subjects\/scores(\?|$)/, 'Scores'],
  [/^\/subjects\/bulk-entry(\?|$)/, 'BulkEntry'],
  [/^\/subjects\/broadsheet(\?|$)/, 'Broadsheet'],
  [/^\/subjects\/comments(\?|$)/, 'ReportComments'],
  [/^\/subjects\/affective(\?|$)/, 'Behaviour'],
  [/^\/subjects\/report-cards\/print-all(\?|$)/, 'PrintAll'],
  [/^\/subjects\/report-card\/\d+(\?|$)/, 'ReportCard'],
  // analysis
  [/^\/subjects\/analytics(\?|$)/, 'Analytics'],
  [/^\/subjects\/analytics\/institution(\?|$)/, 'Institution'],
  [/^\/subjects\/analytics\/subject(\?|$)/, 'SubjectScorecard'],
  [/^\/subjects\/analytics\/teacher(\?|$)/, 'TeacherScorecard'],
  [/^\/subjects\/broadsheet\/explore(\?|$)/, 'Explore'],
  [/^\/subjects\/broadsheet\/combine(\?|$)/, 'Combine'],
  // catalogue
  [/^\/subjects\/?(\?|$)/, 'Subjects'],
  [/^\/subjects\/add(\?|$)/, 'SubjectForm'],
  [/^\/subjects\/\d+\/edit(\?|$)/, 'SubjectForm'],
  [/^\/subjects\/bulk-add(\?|$)/, 'SubjectsBulkAdd'],
  [/^\/subjects\/class-subjects(\?|$)/, 'ClassSubjects'],
  [/^\/subjects\/class-subjects\/assign(\?|$)/, 'AssignSubjects'],
  [/^\/subjects\/class-subjects\/\d+\/edit(\?|$)/, 'EditClassSubject'],
  // result checker
  [/^\/scratch-cards\/?(\?|$)/, 'Scratchcards'],
  [/^\/scratch-cards\/logs(\?|$)/, 'ScratchLogs'],
  // reports
  [/^\/reports\/?(\?|$)/, 'Reports'],
  [/^\/reports\/summary(\?|$)/, 'ReportsSummary'],
  [/^\/reports\/export\/class-students(\?(?!.*assignment_id=\d)|$)/, 'ExportClass'],
  [/^\/reports\/import\/students(\?|$)/, 'ImportStudents'],
  // areas the app already had
  [/^\/attendance\/?(\?|$)/, 'Attendance'],
  [/^\/timetable\/mine(\?|$)/, 'Timetable'],
  [/^\/finance\/?(\?|$)/, 'Fees'],
  [/^\/communication\/?(\?|$)/, 'Messages'],
]);
