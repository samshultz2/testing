import React, { useEffect, useState } from 'react';
import { Linking } from 'react-native';
import * as QuickActions from 'expo-quick-actions';
import { Platform, Pressable, ScrollView, View } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { NavigationContainer, DefaultTheme, DarkTheme } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';
import { useFonts } from 'expo-font';
import Ionicons from '@expo/vector-icons/Ionicons';
import { DMSans_400Regular } from '@expo-google-fonts/dm-sans/400Regular';
import { DMSans_500Medium } from '@expo-google-fonts/dm-sans/500Medium';
import { DMSans_600SemiBold } from '@expo-google-fonts/dm-sans/600SemiBold';
import { DMSans_700Bold } from '@expo-google-fonts/dm-sans/700Bold';
import { SpaceGrotesk_600SemiBold } from '@expo-google-fonts/space-grotesk/600SemiBold';
import { SpaceGrotesk_700Bold } from '@expo-google-fonts/space-grotesk/700Bold';
import { AuthProvider, useAuth } from './src/auth';
import { C, DARK, F, Loading, Text } from './src/ui';
import SchoolScreen from './src/screens/SchoolScreen';
import LoginScreen from './src/screens/LoginScreen';
import PasswordScreen from './src/screens/PasswordScreen';
import HomeScreen from './src/screens/HomeScreen';
import AttendanceScreen from './src/screens/AttendanceScreen';
import ScoresScreen from './src/screens/ScoresScreen';
import TimetableScreen from './src/screens/TimetableScreen';
import StudentsScreen from './src/screens/students/ListScreen';
import StudentScreen from './src/screens/students/ProfileScreen';
import StudentFormScreen from './src/screens/students/FormScreen';
import { StudentsExportScreen, StudentsPasteScreen, StudentsPhotosScreen, StudentsTrashScreen, StudentsUpdatePasteScreen } from './src/screens/students/ToolScreens';
import FeesScreen, { FeeStudentScreen } from './src/screens/FeesScreen';
import NoticesScreen, { NewNoticeScreen } from './src/screens/NoticesScreen';
import QuickAddButton from './src/components/QuickAddButton';

const Blank = () => null;
import MessagesScreen, { MessageScreen } from './src/screens/MessagesScreen';
import MeScreen from './src/screens/MeScreen';
import MenuScreen from './src/screens/MenuScreen';
import MyClassScreen from './src/screens/MyClassScreen';
import AreaScreen from './src/screens/AreaScreen';
import './src/routes';
import { AppLock, NotificationsScreen, OfflineBar, OutboxScreen, ScanScreen, SearchScreen } from './src/screens/NativeScreens';
import { touchWatch } from './src/touch';
import { navRef, openPath, rootNav, startNotifications } from './src/push';
import { startAutoUpdate } from './src/autoUpdate';
import UpdatingCover from './src/components/UpdatingCover';
import { report, setScreen, startProblemReports } from './src/crash';
import { startOutbox } from './src/outbox';
import { biometricsReady, lockPref } from './src/native';
import { scanAndCheckIn, scanAnything } from './src/scanActions';
import WorkflowScreen from './src/screens/results/WorkflowScreen';
import BroadsheetScreen from './src/screens/results/BroadsheetScreen';
import BulkEntryScreen from './src/screens/results/BulkEntryScreen';
import { ScoreImportScreen, ScoreImportsScreen } from './src/screens/results/ImportScreens';
import { ExamHallPlanScreen, ExamHallsScreen } from './src/screens/exams/HallScreens';
import { AnalyticsHubScreen, ExamAspirationsScreen, ExamByClassScreen, ExamCutoffsScreen, ExamFocusScreen, ExamInsightsScreen, ExamPredictionScreen, ExamPredictionsScreen, ExamReadinessScreen, ExamTrendsScreen, ExamWatchlistScreen, SubjectEnrolmentScreen, WaecBroadsheetScreen, WaecModelScreen } from './src/screens/exams/AnalyticsScreens';
import { ExamReportScreen } from './src/screens/exams/ExamReportScreen';
import { MockDeepScreen, MockHubScreen, MockItemsScreen, MockJambAnalyticsScreen, MockJambExamScreen, MockJambStudentScreen, MockMasteryScreen, MockTrendsScreen, MockValidationScreen, MockWaecAnalyticsScreen, MockWaecBroadsheetScreen, MockWaecExamScreen, MockWaecStudentScreen, MockWaecSubjectScreen } from './src/screens/exams/MockScreens';
import { PdfOptionsScreen } from './src/screens/PdfOptionsScreen';
import { ExamLevelsScreen, SchoolExamAnalyticsScreen, SchoolExamBroadsheetScreen, SchoolExamCompareScreen, SchoolExamEntryScreen, SchoolExamPasteScreen, SchoolExamScreen, SchoolExamSettingsScreen, SchoolExamStudentScreen, SchoolExamSubjectScreen } from './src/screens/exams/SchoolExamScreens';
import { BroadsheetPrintScreen } from './src/screens/exams/BroadsheetPrintScreen';
import { GradeBreakdownExportScreen, GradeBreakdownScreen, GradeDistEditScreen, GradeDistImportScreen, GradeDistManageScreen } from './src/screens/exams/GradeBreakdownScreens';
import { MockExamFormScreen, MockJambEntryScreen, MockToTermScreen, MockWaecEntryHubScreen, MockWaecGridScreen, MockWaecPasteScreen, MockWaecStudentEntryScreen } from './src/screens/exams/MockEntryScreens';
import { BoardAnalyticsScreen, ExamImportScreen, ExamQuickScreen, ExamReadScreen } from './src/screens/exams/ExamToolsScreens';
import { AdmApplicantScreen, AdmApplicantsScreen, AdmDashboardScreen, AdmFormScreen } from './src/screens/admin/AdmissionsScreens';
import { AlumniAnalyticsScreen, AlumniScreen, DocChecksScreen, GraduateCompareScreen, GraduateProfileScreen, GraduatesScreen, GraduateSss3Screen, PromoHistoryScreen, PromoHomeScreen, PromoProcessScreen, PromoRuleFormScreen, PromoRulesScreen } from './src/screens/admin/PromotionScreens';
import { HrAttendanceScreen, HrDeductionAmountsScreen, HrDepartmentsScreen, HrHomeScreen, HrLeaveScreen, HrLoanNewScreen, HrLoanScreen, HrLoansScreen, HrPayrollRunScreen, HrPayrollScreen, HrRecruitmentScreen, HrReportsScreen, HrSettingsScreen, HrStaffFormScreen, HrStaffProfileScreen, HrStaffScreen, HrVacancyScreen } from './src/screens/admin/HrScreens';
import { EvAgendaScreen, EvCalendarScreen, EvImportScreen } from './src/screens/admin/EventsScreens';
import { SetAcademicScreen, SetAssessmentsScreen, SetAuditScreen, SetBackupScreen, SetBranchesScreen, SetGradesScreen, SetNotificationsScreen, SetOcrScreen, SetStaffAlertsScreen, SetTestStudentScreen, SetPaymentsScreen, SetSchoolScreen, SetSlotsScreen, SetTraitsScreen, SettingsScreen } from './src/screens/admin/SettingsScreens';
import { TtBackupsScreen, TtClassScreen, TtEditScreen } from './src/screens/admin/ClassTimetableScreens';
import { GenBatchScreen, GenEditScreen, GenGenerateScreen, GenHomeScreen, GenMasterScreen, GenReportsScreen, GenResultsScreen, GenTeacherTtScreen } from './src/screens/admin/GeneratorScreens';
import { GenAssignmentsScreen, GenClashRulesScreen, GenClassScreen, GenClassesScreen, GenClassSubjectsScreen, GenRoomsScreen, GenRulesScreen, GenSettingsScreen, GenStreamScreen, GenStreamsScreen, GenStreamSubjectsScreen, GenSubjectsScreen, GenTeacherScreen, GenTeachersScreen } from './src/screens/admin/GenSetupScreens';
import { UserFormScreen, UserGroupsScreen, UserScreen, UsersAccessScreen, UsersScreen } from './src/screens/admin/UsersScreens';
import { LibBooksScreen, LibBorrowerScreen, LibBorrowersScreen, LibHomeScreen, LibIssueScreen, LibLoansScreen, LibReadingListsScreen, LibReportsScreen, LibReservationsScreen, LibSettingsScreen } from './src/screens/admin/LibraryScreens';
import { SalesAnalyticsScreen, SalesAssetAuditScreen, SalesAssetScreen, SalesAssetsScreen, SalesCountScreen, SalesCountsScreen, SalesHistoryScreen, SalesHomeScreen, SalesMovementsScreen, SalesNewScreen, SalesProductsScreen, SalesPromosScreen, SalesPurchaseScreen, SalesPurchasesScreen, SalesReportsScreen, SalesSupplierScreen, SalesSuppliersScreen, SalesBatchesScreen, SalesAssetAnalyticsScreen } from './src/screens/admin/SalesScreens';
import { FinAccountingScreen, FinBatchScreen, FinBillingScreen, FinCollectionsScreen, FinDefaultersScreen, FinExpensesScreen, FinHomeScreen, FinInstallmentsScreen, FinItemsScreen, FinLedgerScreen, FinPaymentEditScreen, FinPaymentsScreen, FinRecordScreen, FinReportsScreen, FinSearchScreen, FinStatementScreen, FinStructureScreen } from './src/screens/admin/FinanceScreens';
import { AcArmsScreen, AcAssignmentScreen, AcAssignmentsScreen, AcClassesScreen, AcCopyScreen, AcSessionFormScreen, AcSessionsScreen, AcSetupScreen, AcTermFormScreen, AcTermScreen, AcTermsScreen } from './src/screens/admin/AcademicsScreens';
import { MockAdmissionTargetsScreen, MockBankAnalyticsScreen, MockBankScreen, MockBankSyllabusScreen, MockNeedsImagesScreen, MockNovelChapterScreen, MockNovelReadingScreen, MockNovelScreen, MockNovelsScreen, MockReportsScreen, MockUncodedScreen } from './src/screens/exams/MockBankScreens';
import { BranchOverviewScreen, DashboardCustomizeScreen, ErrorLogScreen, GenTeacherImportScreen, ScanBatchScreen, ShareAppScreen, StudyAdminScreen, StudyNoteScreen, StudyNotesScreen, StudyVariantsScreen, StudyVariantEditScreen, StudyVariantFormulaScreen, StudyVersionsScreen, StudyWorkScreen, TasksScreen, TermAssessmentScreen, TermAssessmentsScreen } from './src/screens/Gap2Screens';
import { AdmissionsDataScreen, CheckinQrScreen, CheckinScreen, DocTemplatesScreen, DuplicatesScreen, ExamSittingScreen, ExamSubjectsScreen, MoveRecordsScreen, PerformanceScreen, StudyGroupSetScreen, StudyGroupsScreen, SupportScreen, SupportThreadScreen, TimetableDesignerScreen, WaecNumbersScreen, WaecVerifyScreen } from './src/screens/GapScreens';
import { CbtBankImportScreen, CbtBankScreen, CbtFillFromJambScreen, CbtLabSetupScreen, CbtSettingsScreen, CbtStudentActivityScreen, CbtStudentTopicsScreen, CbtSubjectTopicsScreen, CbtSyllabusScreen } from './src/screens/exams/CbtBankScreens';
import { CbtActivityScreen, CbtBankPickScreen, CbtDashboardScreen, CbtExamFormScreen, CbtExamScreen, CbtItemsScreen, CbtMonitorScreen, CbtPasswordsScreen, CbtResultsScreen, CbtReviewScreen } from './src/screens/exams/CbtScreens';
import { ExamTimetablePasteScreen, ExamTimetableScreen, ExamTimetablesScreen } from './src/screens/exams/TimetableScreens';
import { CbtQuestionEditorScreen } from './src/screens/exams/CbtQuestionEditor';
import { WaecCertBulkScreen, WaecCertScreen, WaecCertTemplatesScreen } from './src/screens/exams/WaecCertScreens';
import { ExamEntryScreen, ExamResultsScreen, ExamStudentScreen, ExamSubjectScreen, JambResultsScreen, JambStudentScreen } from './src/screens/exams/ExternalScreens';
import CommentsScreen from './src/screens/results/CommentsScreen';
import BehaviourScreen from './src/screens/results/BehaviourScreen';
import PrintAllScreen from './src/screens/results/PrintAllScreen';
import ReportCardScreen from './src/screens/results/ReportCardScreen';
import { AnalyticsScreen, InstitutionScreen, SubjectScorecardScreen, TeacherScorecardScreen } from './src/screens/results/AnalyticsScreens';
import { CombineScreen, ExploreScreen } from './src/screens/results/ExploreScreens';
import { AssignSubjectsScreen, ClassSubjectsScreen, EditClassSubjectScreen, SubjectFormScreen, SubjectsBulkAddScreen, SubjectsScreen } from './src/screens/results/CatalogScreens';
import { ScratchcardsScreen, ScratchLogsScreen } from './src/screens/results/ScratchcardsScreens';
import { ExportClassScreen, ImportStudentsScreen, ReportsScreen, ReportsSummaryScreen } from './src/screens/results/ReportsScreens';
import { AttMarkScreen, AttWeekScreen } from './src/screens/attendance/MarkScreens';
import { AttAlertsScreen, AttDailyScreen, AttTermlyScreen, AttWeeklyScreen } from './src/screens/attendance/ReportScreens';
import { AttFollowUpScreen } from './src/screens/attendance/FollowUpScreen';
import { ResOfflineClassScreen, ResOfflineScreen, ResOfflineStudentScreen } from './src/screens/results/OfflineResultsScreens';
import { startResultsSync } from './src/offline/results';
import { startPageSync } from './src/offline/pages';
import { AttAnalyticsScreen, AttInterventionsScreen, AttStudentScreen } from './src/screens/attendance/InsightScreens';
import CampaignScreen from './src/screens/comms/CampaignScreen';
import { AnnouncementsScreen, CommsComposeScreen, CommsHistoryScreen, CommsHubScreen, CommsReportsScreen, CommsSettingsScreen, ContactsScreen, InboxScreen, InboxThreadScreen, TemplatesScreen } from './src/screens/comms/CommsScreens';
import { tbg, tfg, tbd } from './src/theme';
import { AttOfflineOverviewScreen, AttOfflineStatsScreen, OfflineLockScreen, OfflineScreen } from './src/screens/OfflineScreens';
import { startAttendanceSync, syncAttendance } from './src/offline/attendance';
import { startScoreSync, syncScores } from './src/offline/scores';
import { startClockSync, syncClock } from './src/offline/clock';
import { startLibrarySync, syncLibrary } from './src/offline/library';
import { startStudentSync } from './src/offline/students';
import { startCallSync } from './src/offline/calls';
import { LibDeskScreen } from './src/screens/admin/LibDeskScreen';

const Stack = createNativeStackNavigator();
const Tabs = createBottomTabNavigator();

const BASE = DARK ? DarkTheme : DefaultTheme;
const theme = { ...BASE, colors: { ...BASE.colors, primary: C.brand, background: C.bg, card: C.bg, text: C.ink, border: C.line } };
const header = {
  headerStyle: { backgroundColor: C.bg }, headerShadowVisible: false, headerTintColor: C.ink,
  headerTitleStyle: { fontFamily: F.head, fontSize: 19, color: C.ink }, headerBackButtonDisplayMode: 'minimal' as const,
  contentStyle: { backgroundColor: C.bg },
  animation: 'slide_from_right' as const,       // native, smooth on old phones too
};
type IconName = React.ComponentProps<typeof Ionicons>['name'];
const icon = (name: string) => ({ color, focused }: { color: string; focused: boolean }) =>
  // Material-style pill behind the selected tab's icon.
  <View style={{ width: 56, height: 30, borderRadius: 15, alignItems: 'center', justifyContent: 'center',
    backgroundColor: focused && /^#[0-9a-f]{6}$/i.test(tfg(color)) ? tfg(color) + '1f' : 'transparent' }}>
    <Ionicons name={(focused ? name : name + '-outline') as IconName} size={22} color={tfg(color)} />
  </View>;

function MainTabs() {
  // Room for an icon plus a DM Sans label, plus the phone's navigation-bar inset.
  const insets = useSafeAreaInsets();
  const { features, user } = useAuth();
  // The second tab is the thing this person opens most: class teachers take
  // registers, bursars take fees, everyone else browses students.
  // The same tabs online and offline (students, registers and profiles all work offline).
  const second = features.attendance && user?.is_teacher && !user?.is_admin ? 'register'
    : features.students ? 'students' : features.fees && !(user?.is_teacher && !user?.is_admin) ? 'fees' : null;
  return (
    <Tabs.Navigator screenOptions={{
      headerShown: false, tabBarActiveTintColor: C.brand, tabBarInactiveTintColor: C.faint, tabBarAllowFontScaling: false,
      tabBarLabelStyle: { fontSize: 11.5, lineHeight: 15, fontFamily: F.semi, marginTop: 2 },
      tabBarStyle: { backgroundColor: tbg('#fff'), borderTopColor: C.line, height: 64 + insets.bottom },
      tabBarItemStyle: { paddingTop: 6 },
      tabBarIconStyle: { width: 56, height: 30 },   // as big as the pill (Android squeezes the icon out of a smaller box)
      sceneStyle: { backgroundColor: C.bg },
    }}>
      <Tabs.Screen name="Home" component={HomeScreen} options={{ tabBarIcon: icon('home'), title: 'Home' }} />
      {second === 'register' ? <Tabs.Screen name="Register" component={AttMarkScreen} options={{ tabBarIcon: icon('checkbox'), title: 'Register', headerShown: true, headerTitle: 'Attendance', ...tabHeader }} />
        : second === 'students' ? <Tabs.Screen name="Students" component={StudentsScreen} options={{ tabBarIcon: icon('people'), title: 'Students', headerShown: true, ...tabHeader }} />
        : second === 'fees' ? <Tabs.Screen name="FeesTab" component={FeesScreen} options={{ tabBarIcon: icon('wallet'), title: 'Fees', headerShown: true, headerTitle: 'Fees and payments', ...tabHeader }} />
        : null}
      <Tabs.Screen name="QuickAdd" component={Blank} options={{ title: '', tabBarButton: () => <QuickAddButton /> }} />
      <Tabs.Screen name="All" component={MenuScreen} options={{ tabBarIcon: icon('grid'), title: 'Menu' }} />
      <Tabs.Screen name="Me" component={MeScreen} options={{ tabBarIcon: icon('person-circle'), title: 'Me' }} />
    </Tabs.Navigator>
  );
}

const tabHeader = { headerStyle: { backgroundColor: C.bg }, headerShadowVisible: false, headerTintColor: C.ink,
  headerTitleStyle: { fontFamily: F.head, fontSize: 19, color: C.ink } };

function Root() {
  const { ready, baseUrl, school, user, locked } = useAuth();
  if (!ready) return <Loading page text="Starting…" />;
  if (locked) return <OfflineLockScreen />;
  return (
    <Stack.Navigator screenOptions={header}>
      {!baseUrl || !school ? (
        <Stack.Screen name="School" component={SchoolScreen} options={{ headerShown: false }} />
      ) : !user ? (
        <Stack.Screen name="Login" component={LoginScreen} options={{ headerShown: false }} />
      ) : user.must_change_password ? (
        <Stack.Screen name="ForcedPassword" component={PasswordScreen} options={{ headerShown: false }} />
      ) : (
        <>
          <Stack.Screen name="Main" component={MainTabs} options={{ headerShown: false }} />
          <Stack.Screen name="Scan" component={ScanScreen} options={{ title: 'Scan', headerTransparent: true, headerTintColor: '#fff', headerTitleStyle: { fontFamily: F.head, fontSize: 19, color: '#fff' } }} />
          <Stack.Screen name="Area" component={AreaScreen} options={({ route }: any) => ({ title: route.params?.title || 'Menu' })} />
          <Stack.Screen name="Search" component={SearchScreen} options={{ title: 'Search everything' }} />
          <Stack.Screen name="Notifications" component={NotificationsScreen} options={{ title: 'Notifications' }} />
          <Stack.Screen name="Outbox" component={OutboxScreen} options={{ title: 'Waiting to send' }} />
          <Stack.Screen name="Offline" component={OfflineScreen} options={{ title: 'Working offline' }} />
          <Stack.Screen name="MyClass" component={MyClassScreen} options={{ title: 'My class' }} />
          <Stack.Screen name="AttOfflineOverview" component={AttOfflineOverviewScreen} options={{ title: 'Attendance (offline)' }} />
          <Stack.Screen name="AttOfflineStats" component={AttOfflineStatsScreen} options={{ title: 'Class figures' }} />
          <Stack.Screen name="Attendance" component={AttendanceScreen} />
          <Stack.Screen name="AttMark" component={AttMarkScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="AttWeek" component={AttWeekScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="AttDaily" component={AttDailyScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="AttWeekly" component={AttWeeklyScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="AttTermly" component={AttTermlyScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="AttAlerts" component={AttAlertsScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="AttFollowUp" component={AttFollowUpScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="ResOffline" component={ResOfflineScreen} options={{ title: 'Results' }} />
          <Stack.Screen name="ResOfflineClass" component={ResOfflineClassScreen} options={{ title: 'Results' }} />
          <Stack.Screen name="ResOfflineStudent" component={ResOfflineStudentScreen} options={{ title: 'Report' }} />
          <Stack.Screen name="AttStudent" component={AttStudentScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="AttAnalytics" component={AttAnalyticsScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="AttInterventions" component={AttInterventionsScreen} options={{ title: 'Attendance' }} />
          <Stack.Screen name="Campaign" component={CampaignScreen} options={{ title: 'Message to parents' }} />
          <Stack.Screen name="Scores" component={ScoresScreen} options={{ title: 'CA and exam scores' }} />
          <Stack.Screen name="Timetable" component={TimetableScreen} options={{ title: 'My timetable' }} />
          <Stack.Screen name="TtClass" component={TtClassScreen} options={{ title: 'Class timetable' }} />
          <Stack.Screen name="TtEdit" component={TtEditScreen} options={{ title: 'Edit timetable' }} />
          <Stack.Screen name="Settings" component={SettingsScreen} options={{ title: 'Settings' }} />
          <Stack.Screen name="SetSchool" component={SetSchoolScreen} options={{ title: 'School info' }} />
          <Stack.Screen name="SetAcademic" component={SetAcademicScreen} options={{ title: 'Academic rules' }} />
          <Stack.Screen name="SetGrades" component={SetGradesScreen} options={{ title: 'Grade scale' }} />
          <Stack.Screen name="SetTraits" component={SetTraitsScreen} options={{ title: 'Behaviour traits' }} />
          <Stack.Screen name="SetAssessments" component={SetAssessmentsScreen} options={{ title: 'Assessments' }} />
          <Stack.Screen name="SetSlots" component={SetSlotsScreen} options={{ title: 'Timetable periods' }} />
          <Stack.Screen name="SetBranches" component={SetBranchesScreen} options={{ title: 'Branches' }} />
          <Stack.Screen name="SetBackup" component={SetBackupScreen} options={{ title: 'Backups' }} />
          <Stack.Screen name="SetAudit" component={SetAuditScreen} options={{ title: 'Audit log' }} />
          <Stack.Screen name="SetOcr" component={SetOcrScreen} options={{ title: 'AI result reading' }} />
          <Stack.Screen name="SetPayments" component={SetPaymentsScreen} options={{ title: 'Online payments' }} />
          <Stack.Screen name="SetNotifications" component={SetNotificationsScreen} options={{ title: 'My notifications' }} />
          <Stack.Screen name="SetStaffAlerts" component={SetStaffAlertsScreen} options={{ title: 'Staff alerts' }} />
          <Stack.Screen name="SetTestStudent" component={SetTestStudentScreen} options={{ title: 'Test student' }} />
          <Stack.Screen name="TtBackups" component={TtBackupsScreen} options={{ title: 'Timetable backups' }} />
          <Stack.Screen name="GenHome" component={GenHomeScreen} options={{ title: 'Timetable generator' }} />
          <Stack.Screen name="GenGenerate" component={GenGenerateScreen} options={{ title: 'Generate' }} />
          <Stack.Screen name="GenResults" component={GenResultsScreen} options={{ title: 'Generated timetables' }} />
          <Stack.Screen name="GenBatch" component={GenBatchScreen} options={{ title: 'Generated timetable' }} />
          <Stack.Screen name="GenEdit" component={GenEditScreen} options={{ title: 'Edit timetable' }} />
          <Stack.Screen name="GenReports" component={GenReportsScreen} options={{ title: 'Generator reports' }} />
          <Stack.Screen name="GenTeacherTt" component={GenTeacherTtScreen} options={{ title: 'Teacher timetables' }} />
          <Stack.Screen name="GenMaster" component={GenMasterScreen} options={{ title: 'Whole school' }} />
          <Stack.Screen name="GenTeachers" component={GenTeachersScreen} options={{ title: "Generator teachers" }} />
          <Stack.Screen name="GenTeacher" component={GenTeacherScreen} options={{ title: "Teacher" }} />
          <Stack.Screen name="GenAssignments" component={GenAssignmentsScreen} options={{ title: "Who teaches what" }} />
          <Stack.Screen name="GenSubjects" component={GenSubjectsScreen} options={{ title: "Generator subjects" }} />
          <Stack.Screen name="GenClassSubjects" component={GenClassSubjectsScreen} options={{ title: "Periods for each class" }} />
          <Stack.Screen name="GenStreamSubjects" component={GenStreamSubjectsScreen} options={{ title: "Stream periods" }} />
          <Stack.Screen name="GenClasses" component={GenClassesScreen} options={{ title: "Generator classes" }} />
          <Stack.Screen name="GenClass" component={GenClassScreen} options={{ title: "Class" }} />
          <Stack.Screen name="GenStreams" component={GenStreamsScreen} options={{ title: "Streams" }} />
          <Stack.Screen name="GenStream" component={GenStreamScreen} options={{ title: "Stream" }} />
          <Stack.Screen name="GenRooms" component={GenRoomsScreen} options={{ title: "Rooms" }} />
          <Stack.Screen name="GenRules" component={GenRulesScreen} options={{ title: "Timetable rules" }} />
          <Stack.Screen name="GenSettings" component={GenSettingsScreen} options={{ title: "Printing details" }} />
          <Stack.Screen name="GenClashRules" component={GenClashRulesScreen} options={{ title: "Clash rules" }} />
          <Stack.Screen name="Student" component={StudentScreen} options={({ route }: any) => ({ title: route.params?.name || 'Student' })} />
          <Stack.Screen name="StudentsList" component={StudentsScreen} options={{ title: 'Students' }} />
          <Stack.Screen name="StudentForm" component={StudentFormScreen} options={{ title: 'Student' }} />
          <Stack.Screen name="StudentsTrash" component={StudentsTrashScreen} options={{ title: 'Trash' }} />
          <Stack.Screen name="StudentsPaste" component={StudentsPasteScreen} options={{ title: 'Add from a list' }} />
          <Stack.Screen name="StudentsUpdatePaste" component={StudentsUpdatePasteScreen} options={{ title: 'Update from a list' }} />
          <Stack.Screen name="StudentsPhotos" component={StudentsPhotosScreen} options={{ title: 'Passport photos' }} />
          <Stack.Screen name="StudentsExport" component={StudentsExportScreen} options={{ title: 'Export' }} />
          <Stack.Screen name="Fees" component={FeesScreen} options={{ title: 'Fees and payments' }} />
          <Stack.Screen name="FeeStudent" component={FeeStudentScreen} options={({ route }: any) => ({ title: route.params?.name || 'Fees' })} />
          <Stack.Screen name="Notices" component={NoticesScreen} options={{ title: 'Notices' }} />
          <Stack.Screen name="NewNotice" component={NewNoticeScreen} options={{ title: 'New notice' }} />
          <Stack.Screen name="Messages" component={MessagesScreen} options={{ title: 'Messages to parents' }} />
          <Stack.Screen name="Compose" component={CommsComposeScreen} options={{ title: 'New message' }} />
          <Stack.Screen name="CommsHub" component={CommsHubScreen} options={{ title: 'Communication' }} />
          <Stack.Screen name="Inbox" component={InboxScreen} options={{ title: 'Inbox' }} />
          <Stack.Screen name="InboxThread" component={InboxThreadScreen} options={{ title: 'Chat' }} />
          <Stack.Screen name="Announcements" component={AnnouncementsScreen} options={{ title: 'Announcements' }} />
          <Stack.Screen name="CommsHistory" component={CommsHistoryScreen} options={{ title: 'History' }} />
          <Stack.Screen name="CommsTemplates" component={TemplatesScreen} options={{ title: 'Templates' }} />
          <Stack.Screen name="CommsContacts" component={ContactsScreen} options={{ title: 'Contacts' }} />
          <Stack.Screen name="CommsReports" component={CommsReportsScreen} options={{ title: 'Reports' }} />
          <Stack.Screen name="CommsSettings" component={CommsSettingsScreen} options={{ title: 'Messaging settings' }} />
          <Stack.Screen name="Message" component={MessageScreen} options={{ title: 'Message' }} />
          <Stack.Screen name="Password" component={PasswordScreen} options={{ title: 'Change password' }} />
          {/* Website areas (each loads the website page's own data and permissions) */}
          <Stack.Screen name="ResultsWorkflow" component={WorkflowScreen} options={{ title: 'Results' }} />
          <Stack.Screen name="Broadsheet" component={BroadsheetScreen} options={{ title: 'Broadsheet' }} />
          <Stack.Screen name="BulkEntry" component={BulkEntryScreen} options={{ title: 'Bulk score entry' }} />
          <Stack.Screen name="ScoreImports" component={ScoreImportsScreen} options={{ title: 'Import scores' }} />
          <Stack.Screen name="ScoreImport" component={ScoreImportScreen} options={{ title: 'Import scores' }} />
          <Stack.Screen name="ExamResults" component={ExamResultsScreen} options={{ title: 'Exam results' }} />
          <Stack.Screen name="ExamSubject" component={ExamSubjectScreen} options={{ title: 'Subject' }} />
          <Stack.Screen name="ExamStudent" component={ExamStudentScreen} options={{ title: 'Student results' }} />
          <Stack.Screen name="CbtQuestionEditor" component={CbtQuestionEditorScreen} options={{ title: 'Question' }} />
          <Stack.Screen name="WaecCert" component={WaecCertScreen} options={{ title: 'WAEC result slip' }} />
          <Stack.Screen name="WaecCertBulk" component={WaecCertBulkScreen} options={{ title: 'Result slips in bulk' }} />
          <Stack.Screen name="WaecCertTemplates" component={WaecCertTemplatesScreen} options={{ title: 'Slip templates' }} />
          <Stack.Screen name="JambResults" component={JambResultsScreen} options={{ title: 'JAMB results' }} />
          <Stack.Screen name="JambStudent" component={JambStudentScreen} options={{ title: 'JAMB results' }} />
          <Stack.Screen name="ExamEntry" component={ExamEntryScreen} options={{ title: 'Enter results' }} />
          <Stack.Screen name="ExamTimetables" component={ExamTimetablesScreen} options={{ title: 'Exam timetables' }} />
          <Stack.Screen name="ExamTimetable" component={ExamTimetableScreen} options={{ title: 'Exam timetable' }} />
          <Stack.Screen name="ExamTimetablePaste" component={ExamTimetablePasteScreen} options={{ title: 'Paste papers' }} />
          <Stack.Screen name="ExamHalls" component={ExamHallsScreen} options={{ title: 'Exam halls' }} />
          <Stack.Screen name="ExamHallPlan" component={ExamHallPlanScreen} options={{ title: 'Hall plan' }} />
          <Stack.Screen name="AnalyticsHub" component={AnalyticsHubScreen} options={{ title: 'Exam analytics' }} />
          <Stack.Screen name="ExamTrends" component={ExamTrendsScreen} options={{ title: 'Exam trends' }} />
          <Stack.Screen name="ExamByClass" component={ExamByClassScreen} options={{ title: 'By class' }} />
          <Stack.Screen name="ExamWatchlist" component={ExamWatchlistScreen} options={{ title: 'Watchlist' }} />
          <Stack.Screen name="ExamInsights" component={ExamInsightsScreen} options={{ title: 'Insights' }} />
          <Stack.Screen name="ExamAspirations" component={ExamAspirationsScreen} options={{ title: 'Aspirations' }} />
          <Stack.Screen name="WaecModel" component={WaecModelScreen} options={{ title: "Forecast engine" }} />
          <Stack.Screen name="ExamReadiness" component={ExamReadinessScreen} options={{ title: 'Readiness' }} />
          <Stack.Screen name="ExamPredictions" component={ExamPredictionsScreen} options={{ title: 'Predictions' }} />
          <Stack.Screen name="ExamFocus" component={ExamFocusScreen} options={{ title: 'Focus areas' }} />
          <Stack.Screen name="ExamPrediction" component={ExamPredictionScreen} options={{ title: 'Student outlook' }} />
          <Stack.Screen name="ExamReport" component={ExamReportScreen} options={{ title: 'Exam report' }} />
          <Stack.Screen name="ExamCutoffs" component={ExamCutoffsScreen} options={{ title: 'Cut-off marks' }} />
          <Stack.Screen name="SubjectEnrolment" component={SubjectEnrolmentScreen} options={{ title: 'Subject entries' }} />
          <Stack.Screen name="WaecBroadsheet" component={WaecBroadsheetScreen} options={{ title: 'WAEC broadsheet' }} />
          <Stack.Screen name="AdmDashboard" component={AdmDashboardScreen} options={{ title: 'Admissions' }} />
          <Stack.Screen name="AdmApplicants" component={AdmApplicantsScreen} options={{ title: 'Applicants' }} />
          <Stack.Screen name="AdmApplicant" component={AdmApplicantScreen} options={({ route }: any) => ({ title: route.params?.name || 'Applicant' })} />
          <Stack.Screen name="AdmForm" component={AdmFormScreen} options={{ title: 'Application' }} />
          <Stack.Screen name="PromoHome" component={PromoHomeScreen} options={{ title: 'Promotion' }} />
          <Stack.Screen name="PromoRules" component={PromoRulesScreen} options={{ title: 'Promotion rules' }} />
          <Stack.Screen name="PromoRuleForm" component={PromoRuleFormScreen} options={{ title: 'New rule' }} />
          <Stack.Screen name="PromoProcess" component={PromoProcessScreen} options={{ title: 'Promote a class' }} />
          <Stack.Screen name="PromoHistory" component={PromoHistoryScreen} options={{ title: 'Promotion history' }} />
          <Stack.Screen name="GraduateSss3" component={GraduateSss3Screen} options={{ title: 'Graduate SSS3' }} />
          <Stack.Screen name="Graduates" component={GraduatesScreen} options={{ title: 'Graduates' }} />
          <Stack.Screen name="GraduateProfile" component={GraduateProfileScreen} options={({ route }: any) => ({ title: route.params?.name || 'Graduate' })} />
          <Stack.Screen name="Alumni" component={AlumniScreen} options={{ title: 'Alumni' }} />
          <Stack.Screen name="AlumniAnalytics" component={AlumniAnalyticsScreen} options={{ title: 'Alumni analytics' }} />
          <Stack.Screen name="DocChecks" component={DocChecksScreen} options={{ title: 'Document checks' }} />
          <Stack.Screen name="GraduateCompare" component={GraduateCompareScreen} options={{ title: 'Graduates vs SSS3' }} />
          <Stack.Screen name="AcSetup" component={AcSetupScreen} options={{ title: 'Term setup' }} />
          <Stack.Screen name="AcSessions" component={AcSessionsScreen} options={{ title: 'Sessions' }} />
          <Stack.Screen name="AcSessionForm" component={AcSessionFormScreen} options={{ title: 'Session' }} />
          <Stack.Screen name="AcTerms" component={AcTermsScreen} options={{ title: 'Terms' }} />
          <Stack.Screen name="AcTermForm" component={AcTermFormScreen} options={{ title: 'Term' }} />
          <Stack.Screen name="AcTerm" component={AcTermScreen} options={({ route }: any) => ({ title: route.params?.name || 'Term' })} />
          <Stack.Screen name="AcClasses" component={AcClassesScreen} options={{ title: 'Classes' }} />
          <Stack.Screen name="AcArms" component={AcArmsScreen} options={{ title: 'Arms' }} />
          <Stack.Screen name="AcAssignments" component={AcAssignmentsScreen} options={{ title: 'Class setup' }} />
          <Stack.Screen name="AcAssignment" component={AcAssignmentScreen} options={({ route }: any) => ({ title: route.params?.name || 'Class' })} />
          <Stack.Screen name="AcCopy" component={AcCopyScreen} options={{ title: 'Copy a term' }} />
          <Stack.Screen name="HrHome" component={HrHomeScreen} options={{ title: 'Staff & HR' }} />
          <Stack.Screen name="HrStaff" component={HrStaffScreen} options={{ title: 'Staff' }} />
          <Stack.Screen name="HrStaffProfile" component={HrStaffProfileScreen} options={({ route }: any) => ({ title: route.params?.name || 'Staff member' })} />
          <Stack.Screen name="HrStaffForm" component={HrStaffFormScreen} options={{ title: 'Staff member' }} />
          <Stack.Screen name="HrAttendance" component={HrAttendanceScreen} options={{ title: 'Staff attendance' }} />
          <Stack.Screen name="HrLeave" component={HrLeaveScreen} options={{ title: 'Leave' }} />
          <Stack.Screen name="HrDepartments" component={HrDepartmentsScreen} options={{ title: 'Departments' }} />
          <Stack.Screen name="HrPayroll" component={HrPayrollScreen} options={{ title: 'Payroll' }} />
          <Stack.Screen name="HrPayrollRun" component={HrPayrollRunScreen} options={{ title: 'Payroll run' }} />
          <Stack.Screen name="HrLoans" component={HrLoansScreen} options={{ title: 'Staff loans' }} />
          <Stack.Screen name="HrLoan" component={HrLoanScreen} options={{ title: 'Loan' }} />
          <Stack.Screen name="HrLoanNew" component={HrLoanNewScreen} options={{ title: 'New loan' }} />
          <Stack.Screen name="HrRecruitment" component={HrRecruitmentScreen} options={{ title: 'Recruitment' }} />
          <Stack.Screen name="HrVacancy" component={HrVacancyScreen} options={{ title: 'Vacancy' }} />
          <Stack.Screen name="HrReports" component={HrReportsScreen} options={{ title: 'HR reports' }} />
          <Stack.Screen name="HrSettings" component={HrSettingsScreen} options={{ title: 'HR settings' }} />
          <Stack.Screen name="HrDeductionAmounts" component={HrDeductionAmountsScreen} options={{ title: 'Deduction amounts' }} />
          <Stack.Screen name="EvCalendar" component={EvCalendarScreen} options={{ title: 'Calendar' }} />
          <Stack.Screen name="EvAgenda" component={EvAgendaScreen} options={{ title: 'Events' }} />
          <Stack.Screen name="EvImport" component={EvImportScreen} options={{ title: 'Import a calendar' }} />
          <Stack.Screen name="Users" component={UsersScreen} options={{ title: 'Users' }} />
          <Stack.Screen name="User" component={UserScreen} options={{ title: 'User' }} />
          <Stack.Screen name="UserForm" component={UserFormScreen} options={{ title: 'User' }} />
          <Stack.Screen name="UsersAccess" component={UsersAccessScreen} options={{ title: 'Access by section' }} />
          <Stack.Screen name="UserGroups" component={UserGroupsScreen} options={{ title: 'Permission groups' }} />
          <Stack.Screen name="LibHome" component={LibHomeScreen} options={{ title: 'Library' }} />
          <Stack.Screen name="LibBooks" component={LibBooksScreen} options={{ title: 'Books' }} />
          <Stack.Screen name="LibIssue" component={LibIssueScreen} options={{ title: 'Issue a book' }} />
          <Stack.Screen name="LibDesk" component={LibDeskScreen} options={{ title: 'Library desk' }} />
          <Stack.Screen name="LibLoans" component={LibLoansScreen} options={{ title: 'Loans' }} />
          <Stack.Screen name="LibBorrowers" component={LibBorrowersScreen} options={{ title: 'Borrowers' }} />
          <Stack.Screen name="StudyAdmin" component={StudyAdminScreen} options={{ title: 'Study area' }} />
          <Stack.Screen name="StudyWork" component={StudyWorkScreen} options={{ title: 'Study work' }} />
          <Stack.Screen name="StudyNotes" component={StudyNotesScreen} options={{ title: 'Topic notes' }} />
          <Stack.Screen name="StudyVariants" component={StudyVariantsScreen} options={{ title: 'New numbers' }} />
          <Stack.Screen name="StudyVariantEdit" component={StudyVariantEditScreen} options={{ title: 'Edit new numbers' }} />
          <Stack.Screen name="StudyVariantFormula" component={StudyVariantFormulaScreen} options={{ title: 'Fix the formula' }} />
          <Stack.Screen name="StudyVersions" component={StudyVersionsScreen} options={{ title: 'Versions written by AI' }} />
          <Stack.Screen name="StudyNote" component={StudyNoteScreen} options={{ title: 'Notes' }} />
          <Stack.Screen name="ScanBatch" component={ScanBatchScreen} options={{ title: 'Batch scan' }} />
          <Stack.Screen name="Tasks" component={TasksScreen} options={{ title: 'Background tasks' }} />
          <Stack.Screen name="BranchOverview" component={BranchOverviewScreen} options={{ title: 'Branches' }} />
          <Stack.Screen name="DashCustomize" component={DashboardCustomizeScreen} options={{ title: 'Dashboard blocks' }} />
          <Stack.Screen name="ErrorLog" component={ErrorLogScreen} options={{ title: 'Error log' }} />
          <Stack.Screen name="ShareApp" component={ShareAppScreen} options={{ title: 'Share' }} />
          <Stack.Screen name="TermAssessments" component={TermAssessmentsScreen} options={{ title: 'Assessments by term' }} />
          <Stack.Screen name="TermAssessment" component={TermAssessmentScreen} options={{ title: 'Term assessments' }} />
          <Stack.Screen name="GenTeacherImport" component={GenTeacherImportScreen} options={{ title: 'Import teachers' }} />
          <Stack.Screen name="SalesBatches" component={SalesBatchesScreen} options={{ title: 'Stock batches' }} />
          <Stack.Screen name="SalesAssetAnalytics" component={SalesAssetAnalyticsScreen} options={{ title: 'Asset analytics' }} />
          <Stack.Screen name="LibBorrower" component={LibBorrowerScreen} options={{ title: 'Borrower' }} />
          <Stack.Screen name="LibReservations" component={LibReservationsScreen} options={{ title: 'Reservations' }} />
          <Stack.Screen name="LibReadingLists" component={LibReadingListsScreen} options={{ title: 'Reading lists' }} />
          <Stack.Screen name="LibReports" component={LibReportsScreen} options={{ title: 'Library reports' }} />
          <Stack.Screen name="LibSettings" component={LibSettingsScreen} options={{ title: 'Library settings' }} />
          <Stack.Screen name="SalesHome" component={SalesHomeScreen} options={{ title: 'Sales & stock' }} />
          <Stack.Screen name="SalesNew" component={SalesNewScreen} options={{ title: 'New sale' }} />
          <Stack.Screen name="SalesProducts" component={SalesProductsScreen} options={{ title: 'Products' }} />
          <Stack.Screen name="SalesHistory" component={SalesHistoryScreen} options={{ title: 'Sales history' }} />
          <Stack.Screen name="SalesAnalytics" component={SalesAnalyticsScreen} options={{ title: 'Sales analytics' }} />
          <Stack.Screen name="SalesMovements" component={SalesMovementsScreen} options={{ title: 'Stock movements' }} />
          <Stack.Screen name="SalesSuppliers" component={SalesSuppliersScreen} options={{ title: 'Suppliers' }} />
          <Stack.Screen name="SalesSupplier" component={SalesSupplierScreen} options={{ title: 'Supplier' }} />
          <Stack.Screen name="SalesPurchases" component={SalesPurchasesScreen} options={{ title: 'Purchase orders' }} />
          <Stack.Screen name="SalesPurchase" component={SalesPurchaseScreen} options={{ title: 'Purchase order' }} />
          <Stack.Screen name="SalesPromos" component={SalesPromosScreen} options={{ title: 'Promo codes' }} />
          <Stack.Screen name="SalesCounts" component={SalesCountsScreen} options={{ title: 'Stock counts' }} />
          <Stack.Screen name="SalesCount" component={SalesCountScreen} options={{ title: 'Stock count' }} />
          <Stack.Screen name="SalesReports" component={SalesReportsScreen} options={{ title: 'Shop reports' }} />
          <Stack.Screen name="SalesAssets" component={SalesAssetsScreen} options={{ title: 'Fixed assets' }} />
          <Stack.Screen name="SalesAsset" component={SalesAssetScreen} options={{ title: 'Asset' }} />
          <Stack.Screen name="SalesAssetAudit" component={SalesAssetAuditScreen} options={{ title: 'Asset audit' }} />
          <Stack.Screen name="FinHome" component={FinHomeScreen} options={{ title: 'Finance' }} />
          <Stack.Screen name="FinPayments" component={FinPaymentsScreen} options={{ title: 'Payments' }} />
          <Stack.Screen name="FinRecord" component={FinRecordScreen} options={{ title: 'Record a payment' }} />
          <Stack.Screen name="FinBatch" component={FinBatchScreen} options={{ title: 'Receipts' }} />
          <Stack.Screen name="FinPaymentEdit" component={FinPaymentEditScreen} options={{ title: 'Edit payment' }} />
          <Stack.Screen name="FinStatement" component={FinStatementScreen} options={({ route }: any) => ({ title: route.params?.name || 'Statement' })} />
          <Stack.Screen name="FinDefaulters" component={FinDefaultersScreen} options={{ title: 'Who owes' }} />
          <Stack.Screen name="FinStructure" component={FinStructureScreen} options={{ title: 'Fee structure' }} />
          <Stack.Screen name="FinItems" component={FinItemsScreen} options={{ title: 'Fee items' }} />
          <Stack.Screen name="FinExpenses" component={FinExpensesScreen} options={{ title: 'Expenses' }} />
          <Stack.Screen name="FinCollections" component={FinCollectionsScreen} options={{ title: 'Collections' }} />
          <Stack.Screen name="FinReports" component={FinReportsScreen} options={{ title: 'Finance reports' }} />
          <Stack.Screen name="FinLedger" component={FinLedgerScreen} options={{ title: 'Ledger' }} />
          <Stack.Screen name="FinAccounting" component={FinAccountingScreen} options={{ title: 'Accounts' }} />
          <Stack.Screen name="FinBilling" component={FinBillingScreen} options={{ title: 'Billing tools' }} />
          <Stack.Screen name="FinInstallments" component={FinInstallmentsScreen} options={{ title: 'Instalments' }} />
          <Stack.Screen name="FinSearch" component={FinSearchScreen} options={{ title: 'Search finance' }} />
          <Stack.Screen name="MockHub" component={MockHubScreen} options={{ title: 'Mock exams' }} />
          <Stack.Screen name="MockTrends" component={MockTrendsScreen} options={{ title: 'Mock trends' }} />
          <Stack.Screen name="MockDeep" component={MockDeepScreen} options={{ title: 'Deep analysis' }} />
          <Stack.Screen name="MockItems" component={MockItemsScreen} options={{ title: 'Question analysis' }} />
          <Stack.Screen name="MockJambExam" component={MockJambExamScreen} options={{ title: 'Mock JAMB' }} />
          <Stack.Screen name="MockJambAnalytics" component={MockJambAnalyticsScreen} options={{ title: 'Compare mocks' }} />
          <Stack.Screen name="MockValidation" component={MockValidationScreen} options={{ title: 'Mock vs real' }} />
          <Stack.Screen name="MockMastery" component={MockMasteryScreen} options={{ title: 'Topic mastery' }} />
          <Stack.Screen name="MockJambStudent" component={MockJambStudentScreen} options={{ title: 'Mock JAMB progress' }} />
          <Stack.Screen name="MockWaecAnalytics" component={MockWaecAnalyticsScreen} options={{ title: 'Mock WAEC analysis' }} />
          <Stack.Screen name="MockWaecSubject" component={MockWaecSubjectScreen} options={{ title: 'Subject' }} />
          <Stack.Screen name="MockWaecBroadsheet" component={MockWaecBroadsheetScreen} options={{ title: 'Broadsheet' }} />
          <Stack.Screen name="MockWaecExam" component={MockWaecExamScreen} options={{ title: 'Mock WAEC' }} />
          <Stack.Screen name="MockWaecStudent" component={MockWaecStudentScreen} options={{ title: 'Mock WAEC progress' }} />
          <Stack.Screen name="ExamQuick" component={ExamQuickScreen} options={{ title: 'Quick entry' }} />
          <Stack.Screen name="ExamRead" component={ExamReadScreen} options={{ title: 'Read a result' }} />
          <Stack.Screen name="ExamImport" component={ExamImportScreen} options={{ title: 'Import results' }} />
          <Stack.Screen name="BoardAnalytics" component={BoardAnalyticsScreen} options={{ title: 'Analysis' }} />
          <Stack.Screen name="MockExamForm" component={MockExamFormScreen} options={{ title: 'Mock exam' }} />
          <Stack.Screen name="MockJambEntry" component={MockJambEntryScreen} options={{ title: 'Enter Mock JAMB scores' }} />
          <Stack.Screen name="ExamLevels" component={ExamLevelsScreen} options={{ title: 'Exam levels' }} />
          <Stack.Screen name="SchoolExams" component={SchoolExamScreen} options={{ title: 'Exam results' }} />
          <Stack.Screen name="SchoolExamEntry" component={SchoolExamEntryScreen} options={{ title: 'Enter results' }} />
          <Stack.Screen name="SchoolExamPaste" component={SchoolExamPasteScreen} options={{ title: 'Quick entry' }} />
          <Stack.Screen name="SchoolExamStudent" component={SchoolExamStudentScreen} options={{ title: 'Candidate' }} />
          <Stack.Screen name="SchoolExamBroadsheet" component={SchoolExamBroadsheetScreen} options={{ title: 'Broadsheet' }} />
          <Stack.Screen name="SchoolExamSubject" component={SchoolExamSubjectScreen} options={{ title: 'Subject' }} />
          <Stack.Screen name="SchoolExamAnalytics" component={SchoolExamAnalyticsScreen} options={{ title: 'Analytics' }} />
          <Stack.Screen name="SchoolExamCompare" component={SchoolExamCompareScreen} options={{ title: 'Compare' }} />
          <Stack.Screen name="SchoolExamSettings" component={SchoolExamSettingsScreen} options={{ title: 'Exam settings' }} />
          <Stack.Screen name="BroadsheetPrint" component={BroadsheetPrintScreen} options={{ title: 'Print broadsheet' }} />
          <Stack.Screen name="GradeBreakdown" component={GradeBreakdownScreen} options={{ title: 'Grade breakdown' }} />
          <Stack.Screen name="GradeBreakdownExport" component={GradeBreakdownExportScreen} options={{ title: 'Export' }} />
          <Stack.Screen name="GradeDistImport" component={GradeDistImportScreen} options={{ title: 'Import branch report' }} />
          <Stack.Screen name="GradeDistEdit" component={GradeDistEditScreen} options={{ title: 'Edit branch report' }} />
          <Stack.Screen name="GradeDistManage" component={GradeDistManageScreen} options={{ title: 'Imported reports' }} />
          <Stack.Screen name="PdfOptions" component={PdfOptionsScreen} options={{ title: 'Print options' }} />
          <Stack.Screen name="MockWaecGrid" component={MockWaecGridScreen} options={{ title: 'Grid entry' }} />
          <Stack.Screen name="MockWaecEntryHub" component={MockWaecEntryHubScreen} options={{ title: 'Enter by student' }} />
          <Stack.Screen name="MockWaecStudentEntry" component={MockWaecStudentEntryScreen} options={{ title: 'Student results' }} />
          <Stack.Screen name="MockWaecPaste" component={MockWaecPasteScreen} options={{ title: 'Paste results' }} />
          <Stack.Screen name="MockToTerm" component={MockToTermScreen} options={{ title: 'Copy to term results' }} />
          <Stack.Screen name="CbtDashboard" component={CbtDashboardScreen} options={{ title: 'Online tests' }} />
          <Stack.Screen name="CbtExamForm" component={CbtExamFormScreen} options={{ title: 'Test details' }} />
          <Stack.Screen name="CbtExam" component={CbtExamScreen} options={{ title: 'Test' }} />
          <Stack.Screen name="CbtBankPick" component={CbtBankPickScreen} options={{ title: 'Question bank' }} />
          <Stack.Screen name="CbtResults" component={CbtResultsScreen} options={{ title: 'Test results' }} />
          <Stack.Screen name="CbtItems" component={CbtItemsScreen} options={{ title: 'Item analysis' }} />
          <Stack.Screen name="CbtReview" component={CbtReviewScreen} options={{ title: 'Script' }} />
          <Stack.Screen name="CbtMonitor" component={CbtMonitorScreen} options={{ title: 'Live monitor' }} />
          <Stack.Screen name="CbtPasswords" component={CbtPasswordsScreen} options={{ title: 'Student passwords' }} />
          <Stack.Screen name="CbtActivity" component={CbtActivityScreen} options={{ title: 'Student activity' }} />
          <Stack.Screen name="CbtStudentActivity" component={CbtStudentActivityScreen} options={{ title: 'Student activity' }} />
          <Stack.Screen name="CbtStudentTopics" component={CbtStudentTopicsScreen} options={{ title: 'Study history' }} />
          <Stack.Screen name="CbtBank" component={CbtBankScreen} options={{ title: 'Question bank' }} />
          <Stack.Screen name="CbtBankImport" component={CbtBankImportScreen} options={{ title: 'Import questions' }} />
          <Stack.Screen name="CbtSyllabus" component={CbtSyllabusScreen} options={{ title: 'Syllabus topics' }} />
          <Stack.Screen name="CbtSubjectTopics" component={CbtSubjectTopicsScreen} options={{ title: 'Topic mastery' }} />
          <Stack.Screen name="CbtSettings" component={CbtSettingsScreen} options={{ title: 'CBT settings' }} />
          <Stack.Screen name="CbtLabSetup" component={CbtLabSetupScreen} options={{ title: 'Exam lab setup' }} />
          <Stack.Screen name="MockBank" component={MockBankScreen} options={{ title: 'Question bank' }} />
          <Stack.Screen name="MockBankSyllabus" component={MockBankSyllabusScreen} options={{ title: 'JAMB syllabus' }} />
          <Stack.Screen name="MockUncoded" component={MockUncodedScreen} options={{ title: 'Not yet coded' }} />
          <Stack.Screen name="MockBankAnalytics" component={MockBankAnalyticsScreen} options={{ title: 'Bank analytics' }} />
          <Stack.Screen name="MockNeedsImages" component={MockNeedsImagesScreen} options={{ title: 'Need a picture' }} />
          <Stack.Screen name="MockReports" component={MockReportsScreen} options={{ title: 'Reported questions' }} />
          <Stack.Screen name="MockNovels" component={MockNovelsScreen} options={{ title: 'Recommended novels' }} />
          <Stack.Screen name="MockNovelReading" component={MockNovelReadingScreen} options={{ title: 'How students are reading' }} />
          <Stack.Screen name="MockAdmissionTargets" component={MockAdmissionTargetsScreen} options={{ title: 'Admission targets' }} />
          <Stack.Screen name="MockNovel" component={MockNovelScreen} options={{ title: 'Novel' }} />
          <Stack.Screen name="MockNovelChapter" component={MockNovelChapterScreen} options={{ title: 'Chapter' }} />
          <Stack.Screen name="StudyGroups" component={StudyGroupsScreen} options={{ title: 'Study groups' }} />
          <Stack.Screen name="StudyGroupSet" component={StudyGroupSetScreen} options={{ title: 'Study groups' }} />
          <Stack.Screen name="Support" component={SupportScreen} options={{ title: 'Help & support' }} />
          <Stack.Screen name="SupportThread" component={SupportThreadScreen} options={{ title: 'Support ticket' }} />
          <Stack.Screen name="TimetableDesigner" component={TimetableDesignerScreen} options={{ title: 'Timetable designer' }} />
          <Stack.Screen name="WaecVerify" component={WaecVerifyScreen} options={{ title: 'Check a certificate' }} />
          <Stack.Screen name="Duplicates" component={DuplicatesScreen} options={{ title: 'Possible duplicates' }} />
          <Stack.Screen name="MoveRecords" component={MoveRecordsScreen} options={{ title: 'Move class records' }} />
          <Stack.Screen name="ExamSubjects" component={ExamSubjectsScreen} options={{ title: 'Exam subjects' }} />
          <Stack.Screen name="ExamSitting" component={ExamSittingScreen} options={{ title: 'Sitting' }} />
          <Stack.Screen name="Performance" component={PerformanceScreen} options={{ title: 'Performance' }} />
          <Stack.Screen name="AdmissionsData" component={AdmissionsDataScreen} options={{ title: 'Admissions data' }} />
          <Stack.Screen name="WaecNumbers" component={WaecNumbersScreen} options={{ title: 'Exam numbers' }} />
          <Stack.Screen name="DocTemplates" component={DocTemplatesScreen} options={{ title: 'Document designs' }} />
          <Stack.Screen name="Checkin" component={CheckinScreen} options={{ title: 'Check in' }} />
          <Stack.Screen name="CheckinQr" component={CheckinQrScreen} options={{ title: 'Check-in code' }} />
          <Stack.Screen name="CbtFillFromJamb" component={CbtFillFromJambScreen} options={{ title: 'Fill from Mock JAMB bank' }} />
          <Stack.Screen name="ReportComments" component={CommentsScreen} options={{ title: 'Comments' }} />
          <Stack.Screen name="Behaviour" component={BehaviourScreen} options={{ title: 'Behaviour' }} />
          <Stack.Screen name="PrintAll" component={PrintAllScreen} options={{ title: 'Print report cards' }} />
          <Stack.Screen name="ReportCard" component={ReportCardScreen} options={{ title: 'Report card' }} />
          <Stack.Screen name="Analytics" component={AnalyticsScreen} options={{ title: 'Class analytics' }} />
          <Stack.Screen name="Institution" component={InstitutionScreen} options={{ title: 'Institution analytics' }} />
          <Stack.Screen name="SubjectScorecard" component={SubjectScorecardScreen} options={{ title: 'Subject scorecard' }} />
          <Stack.Screen name="TeacherScorecard" component={TeacherScorecardScreen} options={{ title: 'Teacher scorecard' }} />
          <Stack.Screen name="Explore" component={ExploreScreen} options={{ title: 'Results Explorer' }} />
          <Stack.Screen name="Combine" component={CombineScreen} options={{ title: 'Subject Combination' }} />
          <Stack.Screen name="Subjects" component={SubjectsScreen} options={{ title: 'Subjects' }} />
          <Stack.Screen name="SubjectForm" component={SubjectFormScreen} options={{ title: 'Subject' }} />
          <Stack.Screen name="SubjectsBulkAdd" component={SubjectsBulkAddScreen} options={{ title: 'Add subjects' }} />
          <Stack.Screen name="ClassSubjects" component={ClassSubjectsScreen} options={{ title: 'Class subjects' }} />
          <Stack.Screen name="AssignSubjects" component={AssignSubjectsScreen} options={{ title: 'Assign subjects' }} />
          <Stack.Screen name="EditClassSubject" component={EditClassSubjectScreen} options={{ title: 'Class subject' }} />
          <Stack.Screen name="Scratchcards" component={ScratchcardsScreen} options={{ title: 'Scratch cards' }} />
          <Stack.Screen name="ScratchLogs" component={ScratchLogsScreen} options={{ title: 'Check log' }} />
          <Stack.Screen name="Reports" component={ReportsScreen} options={{ title: 'Reports' }} />
          <Stack.Screen name="ReportsSummary" component={ReportsSummaryScreen} options={{ title: 'School summary' }} />
          <Stack.Screen name="ExportClass" component={ExportClassScreen} options={{ title: 'Export a class' }} />
          <Stack.Screen name="ImportStudents" component={ImportStudentsScreen} options={{ title: 'Import students' }} />
        </>
      )}
    </Stack.Navigator>
  );
}

/** Phone extras while signed in: notifications, the offline outbox, home-screen
 *  shortcuts, edusyncrastaff:// links, the offline bar and the fingerprint lock. */
function SignedInExtras() {
  const { user, features, locked, offline } = useAuth();
  const [lock, setLock] = useState<{ on: boolean; label: string }>({ on: false, label: 'Fingerprint' });
  const live = !!user && !user.must_change_password && !locked;
  // Back after a while: pick up a new update on a main tab (not the register).
  useEffect(() => {
    if (!live) return;
    return startAutoUpdate(navRef, ['Home', 'Students', 'FeesTab', 'All', 'Me']);
  }, [live]);
  // Registers kept on the phone, synced in the background.
  useEffect(() => {
    if (!live || !features.attendance || !user) return;
    return startAttendanceSync(user.id);
  }, [live, features.attendance, user?.id]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!live || !features.scores || !user) return;
    return startScoreSync(user.id);
  }, [live, features.scores, user?.id]); // eslint-disable-line react-hooks/exhaustive-deps
  // The students this person can see, for the list, search and profiles offline.
  useEffect(() => {
    if (!live || !features.students || !user) return;
    return startStudentSync(user.id);
  }, [live, features.students, user?.id]); // eslint-disable-line react-hooks/exhaustive-deps
  // Calls to parents logged on this phone (also with no connection).
  useEffect(() => {
    if (!live || !features.students || !user) return;
    return startCallSync(user.id);
  }, [live, features.students, user?.id]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!live || !features.library_desk || !user) return;
    return startLibrarySync(user.id);
  }, [live, features.library_desk, user?.id]); // eslint-disable-line react-hooks/exhaustive-deps
  // This term's results for the classes this person may see, to read offline.
  useEffect(() => {
    if (!live || !features.results || !user) return;
    return startResultsSync(user.id);
  }, [live, features.results, user?.id]); // eslint-disable-line react-hooks/exhaustive-deps
  // Class timetables and the school calendar fetched ahead, to read offline.
  useEffect(() => {
    if (!live || !user) return;
    return startPageSync(features);
  }, [live, user?.id]); // eslint-disable-line react-hooks/exhaustive-deps
  // Clock-in taps made with no connection.
  useEffect(() => {
    if (!live || !user) return;
    return startClockSync(user.id);
  }, [live, user?.id]); // eslint-disable-line react-hooks/exhaustive-deps
  // Back online after working offline: send what's waiting straight away.
  useEffect(() => {
    if (!live || offline) return;
    if (features.attendance) syncAttendance();
    if (features.scores) syncScores();
    syncClock();
    if (features.library_desk) syncLibrary();
  }, [offline]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!live) return;
    const stops = [startOutbox(), startNotifications()];
    startProblemReports();
    (async () => { const [on, b] = await Promise.all([lockPref.get(), biometricsReady()]); setLock({ on: on && b.ok, label: b.label }); })();
    return () => stops.forEach((f) => f());
  }, [live]);
  // Long-press shortcuts on the app icon.
  useEffect(() => {
    if (!live || Platform.OS === 'web') return;
    const ic = (ios: string) => (Platform.OS === 'android' ? 'ic_launcher' : ios);
    QuickActions.setItems([
      { id: 'checkin', title: 'Check in', icon: ic('symbol:qrcode.viewfinder') },
      ...(features.attendance ? [{ id: 'mark', title: 'Mark attendance', icon: ic('symbol:checklist') }] : []),
      { id: 'search', title: 'Search', icon: ic('search') },
      { id: 'scan', title: 'Scan a code', icon: ic('symbol:barcode.viewfinder') },
    ]).catch(() => {});
    const go = (a?: QuickActions.Action | null) => {
      if (!a) return;
      setTimeout(() => {
        if (a.id === 'checkin') scanAndCheckIn(rootNav);
        else if (a.id === 'mark') rootNav.navigate('AttMark');
        else if (a.id === 'search') rootNav.navigate('Search');
        else if (a.id === 'scan') scanAnything(rootNav);
      }, 400);
    };
    go(QuickActions.initial);
    const sub = QuickActions.addListener(go);
    return () => sub.remove();
  }, [live, features.attendance]);
  // edusyncrastaff://open?path=/students/4 (links carry a page path only).
  useEffect(() => {
    if (!live) return;
    const handle = (url: string | null) => {
      const m = (url || '').match(/^edusyncrastaff:\/\/open\?path=([^&#]+)/i);
      if (m) setTimeout(() => openPath(decodeURIComponent(m[1])), 400);
    };
    Linking.getInitialURL().then(handle).catch(() => {});
    const sub = Linking.addEventListener('url', (e) => handle(e.url));
    return () => sub.remove();
  }, [live]);
  if (!live) return null;
  return (
    <>
      <OfflineBar onOpen={() => rootNav.navigate('Outbox')} onRegisters={features.attendance || features.scores ? () => rootNav.navigate('Offline') : undefined} />
      <AppLock enabled={lock.on} label={lock.label} unlocked={offline} />
    </>
  );
}

/** Shows what went wrong instead of letting the app close, so a staff member can
 *  tell their school (or try again) rather than seeing it vanish. */
class ErrorBoundary extends React.Component<{ children: React.ReactNode }, { error: Error | null }> {
  state = { error: null as Error | null };
  static getDerivedStateFromError(error: Error) { return { error }; }
  componentDidCatch(error: Error) { report(error, true); }
  render() {
    const e = this.state.error;
    if (!e) return this.props.children;
    return (
      <ScrollView contentContainerStyle={{ flexGrow: 1, justifyContent: 'center', padding: 24, backgroundColor: tbg('#fff') }}>
        <Text style={{ fontSize: 20, fontWeight: '700', color: C.ink, marginBottom: 8 }}>Something went wrong</Text>
        <Text style={{ color: C.muted, marginBottom: 12 }}>The app hit a problem. Tap Try again. If it keeps happening, show this message to your school.</Text>
        <View style={{ backgroundColor: tbg('#f4f4f4'), borderRadius: 8, padding: 12, marginBottom: 16 }}>
          <Text selectable style={{ fontSize: 12, color: tfg('#444') }}>{String(e?.message || e).slice(0, 600)}</Text>
        </View>
        <Pressable onPress={() => this.setState({ error: null })} style={{ backgroundColor: C.brand, padding: 14, borderRadius: 10, alignItems: 'center' }}>
          <Text style={{ color: '#fff', fontWeight: '700' }}>Try again</Text>
        </Pressable>
      </ScrollView>
    );
  }
}

export default function App() {
  const [fontsReady] = useFonts({
    DMSans_400Regular, DMSans_500Medium, DMSans_600SemiBold, DMSans_700Bold,
    SpaceGrotesk_600SemiBold, SpaceGrotesk_700Bold, ...Ionicons.font,
  });
  if (!fontsReady) return <View style={{ flex: 1, backgroundColor: C.bg }} />;
  return (
    <ErrorBoundary>
    <SafeAreaProvider>
      <View style={{ flex: 1 }} {...touchWatch}>
      <AuthProvider>
        <NavigationContainer theme={theme} ref={navRef} onReady={() => setScreen(navRef.getCurrentRoute()?.name)} onStateChange={() => setScreen(navRef.getCurrentRoute()?.name)}>
          <StatusBar style={DARK ? 'light' : 'dark'} />
          <Root />
          <SignedInExtras />
        </NavigationContainer>
        <UpdatingCover />
      </AuthProvider>
      </View>
    </SafeAreaProvider>
    </ErrorBoundary>
  );
}
