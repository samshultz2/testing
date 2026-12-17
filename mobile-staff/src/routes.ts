// Website paths → the app screen that shows them. openUrl() looks links up
// here (path plus query), so links inside pages open natively.
import { registerRoutes } from './site';

registerRoutes([
  // term results
  [/^\/subjects\/workflow(\?|$)/, 'ResultsWorkflow'],
  [/^\/subjects\/scores\/scan\?(.*&)?hub=1/, 'ScoreImports'],
  [/^\/subjects\/scores\/(import|scan|paste|subject-sheet-import|broadsheet-import)(\?|$)/, 'ScoreImport'],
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
  // external exams (WAEC / NECO / JAMB)
  [/^\/results\/(waec|neco|jamb)\/add(\?|$)/, 'ExamEntry'],
  [/^\/results\/(waec|neco)\/subject\/[^?]+(\?|$)/, 'ExamSubject'],
  [/^\/results\/(waec|neco)\/student\/\d+(\?|$)/, 'ExamStudent'],
  [/^\/results\/jamb\/student\/\d+(\?|$)/, 'JambStudent'],
  [/^\/results\/(waec|neco)\/?(\?|$)/, 'ExamResults'],
  [/^\/results\/jamb\/?(\?|$)/, 'JambResults'],
  // exam timetable designer
  [/^\/tools\/exam-timetable\/\d+\/paste(\?|$)/, 'ExamTimetablePaste'],
  [/^\/tools\/exam-timetable\/\d+\/?(\?|$)/, 'ExamTimetable'],
  [/^\/tools\/exam-timetable\/?(\?|$)/, 'ExamTimetables'],
  // exam hall allocator
  [/^\/tools\/exam-halls\/plans\/\d+\/?(\?|$)/, 'ExamHallPlan'],
  [/^\/tools\/exam-halls\/?(\?|$)/, 'ExamHalls'],
  // students
  [/^\/students\?(.*&)?tool=paste/, 'StudentsPaste'],
  [/^\/students\/add(\?|$)/, 'StudentForm'],
  [/^\/students\/\d+\/edit(\?|$)/, 'StudentForm'],
  [/^\/students\/trash(\?|$)/, 'StudentsTrash'],
  [/^\/students\/\d+(\?|$)/, 'Student'],
  [/^\/students\/?(\?|$)/, 'StudentsList'],
  // areas the app already had
  [/^\/attendance\/app\?(.*&)?(student_id=\d+|tab=student)/, 'AttStudent'],
  [/^\/attendance\/app\?(.*&)?tab=termly/, 'AttTermly'],
  [/^\/attendance\/app\?(.*&)?tab=weekly/, 'AttWeekly'],
  [/^\/attendance\/app\?(.*&)?tab=daily/, 'AttDaily'],
  [/^\/attendance\/app\?(.*&)?tab=week/, 'AttWeek'],
  [/^\/attendance\/app\?(.*&)?tab=mark/, 'AttMark'],
  [/^\/attendance\/app\?(.*&)?tab=analytics/, 'AttAnalytics'],
  [/^\/attendance\/app\?(.*&)?tab=interventions/, 'AttInterventions'],
  [/^\/attendance\/app\?(.*&)?tab=alerts/, 'AttAlerts'],
  [/^\/attendance\/(app|react)?\/?(\?|$)/, 'Attendance'],
  [/^\/attendance\/mark(\?|$)/, 'AttMark'],
  [/^\/attendance\/week(\?|$)/, 'AttWeek'],
  [/^\/attendance\/daily(\?|$)/, 'AttDaily'],
  [/^\/attendance\/weekly(\?|$)/, 'AttWeekly'],
  [/^\/attendance\/termly(\?|$)/, 'AttTermly'],
  [/^\/attendance\/alerts(\?|$)/, 'AttAlerts'],
  [/^\/communication\/messages\/\d+(\?|$)/, 'Campaign'],
  [/^\/timetable\/mine(\?|$)/, 'Timetable'],
  [/^\/finance\/?(\?|$)/, 'Fees'],
  [/^\/communication\/?(\?|$)/, 'Messages'],
]);
