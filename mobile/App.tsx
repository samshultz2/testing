import { AdmissionTargetScreen } from './src/screens/AdmissionScreen';
import React from 'react';
import { Pressable, ScrollView, StyleSheet, View } from 'react-native';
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
import { C, F, Loading, Text } from './src/ui';
import SchoolScreen from './src/screens/SchoolScreen';
import LoginScreen from './src/screens/LoginScreen';
import { PinLockScreen, ReconnectScreen } from './src/screens/LockScreens';
import HomeScreen from './src/screens/HomeScreen';
import ResultsScreen from './src/screens/ResultsScreen';
import ReportScreen from './src/screens/ReportScreen';
import MockWaecResultScreen from './src/screens/MockWaecResultScreen';
import TimetableScreen from './src/screens/TimetableScreen';
import NoticesScreen from './src/screens/NoticesScreen';
import UpdatesScreen from './src/screens/UpdatesScreen';
import MeScreen from './src/screens/MeScreen';
import { AwakeButton } from './src/awake';
import ExamsScreen from './src/screens/ExamsScreen';
import CbtSitScreen from './src/screens/CbtSitScreen';
import CbtResultScreen from './src/screens/CbtResultScreen';
import MockSitScreen from './src/screens/MockSitScreen';
import MockResultScreen from './src/screens/MockResultScreen';
import MockReviewScreen from './src/screens/MockReviewScreen';
import StudyScreen from './src/screens/StudyScreen';
import { getAndKeep } from './src/useSaved';
import WarmWeb from './src/components/WarmWeb';
import StudySubjectScreen from './src/screens/StudySubjectScreen';
import PracticeScreen from './src/screens/PracticeScreen';
import CardsScreen from './src/screens/CardsScreen';
import ProgressScreen from './src/screens/ProgressScreen';
import CalculatorScreen from './src/screens/CalculatorScreen';
import { PaperHomeScreen, PaperResultScreen, PaperSitScreen, RoundReviewScreen } from './src/screens/PaperScreens';
import {
  LeaderboardScreen, MyReportsScreen, NovelChapterScreen, NovelMarksScreen, NovelPeopleScreen, NovelScreen, NovelWordsScreen, PlanScreen, RepeatsScreen, SprintScreen,
  TopicNotesScreen,
  TopicStepsScreen,
  TopicStepScreen,
  SheetScreen,
  BadgesScreen,
  FriendsScreen,
  ReviseScreen,
} from './src/screens/StudyMoreScreens';
import OfflineStudyScreen, { OfflineSubjectScreen, useReminderRefresh } from './src/screens/OfflineStudyScreen';
import { api } from './src/api';
import { startStudySync } from './src/offline/study';
import { loadLocalMath } from './src/offline/maths';
import { rememberRhythm, schedule } from './src/remind';
import { ChallengeScreen, ChallengesScreen } from './src/screens/ChallengeScreens';
import { navRef, startUpdates } from './src/updates';
import { startAutoUpdate } from './src/autoUpdate';
import UpdatingCover from './src/components/UpdatingCover';
import { report, setScreen, startProblemReports } from './src/crash';
import { DARK, tbg, tfg } from './src/theme';

const Stack = createNativeStackNavigator();
const Tabs = createBottomTabNavigator();

const BASE = DARK ? DarkTheme : DefaultTheme;
const theme = { ...BASE, colors: { ...BASE.colors, primary: C.brand, background: C.bg, card: C.bg, text: C.ink, border: C.line } };
const awake = () => <AwakeButton />;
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
    backgroundColor: focused && /^#[0-9a-f]{6}$/i.test(color) ? color + '1f' : 'transparent' }}>
    <Ionicons name={(focused ? name : name + '-outline') as IconName} size={22} color={color} />
  </View>;

function MainTabs() {
  // React Navigation's default bar is 49pt tall: too short for an icon plus a
  // DM Sans label, which then gets cut off. Give it room (plus the phone's
  // navigation-bar inset, which the bar pads for itself).
  const insets = useSafeAreaInsets();
  return (
    <Tabs.Navigator screenOptions={{
      headerShown: false, tabBarActiveTintColor: C.brand, tabBarInactiveTintColor: C.faint, tabBarAllowFontScaling: false,
      tabBarLabelStyle: { fontSize: 11.5, lineHeight: 15, fontFamily: F.semi, marginTop: 2 },
      tabBarStyle: { backgroundColor: DARK ? C.card : '#fff', borderTopColor: C.line, height: 64 + insets.bottom },
      tabBarItemStyle: { paddingTop: 6 },
      tabBarIconStyle: { width: 56, height: 30 },   // as big as the pill (Android squeezes the icon out of a smaller box)
      sceneStyle: { backgroundColor: C.bg },
    }}>
      <Tabs.Screen name="Home" component={HomeScreen} options={{ tabBarIcon: icon('home'), title: 'Home' }} />
      <Tabs.Screen name="Exams" component={ExamsScreen} options={{ tabBarIcon: icon('create'), title: 'Tests' }} />
      <Tabs.Screen name="Study" component={StudyScreen} options={{ tabBarIcon: icon('book'), title: 'Study' }} />
      <Tabs.Screen name="Results" component={ResultsScreen} options={{ tabBarIcon: icon('ribbon'), title: 'Results' }} />
      <Tabs.Screen name="Me" component={MeScreen} options={{ tabBarIcon: icon('person-circle'), title: 'Me' }} />
    </Tabs.Navigator>
  );
}

/** While signed in: keep offline study in step with the school and set the
 *  study reminders from when this student usually studies. */
function SignedIn({ id }: { id: number }) {
  React.useEffect(() => {
    loadLocalMath();
    const stop = startStudySync(id);
    api.get('/study/rhythm').then((r: any) => rememberRhythm({ chosen: r.chosen })).catch(() => {}).finally(() => { schedule(); });
    getAndKeep('/study?part=1').then((d: any) => rememberRhythm({ size: d?.daily?.size || 0 })).catch(() => {});   // also kept, so Study opens at once
    const stopUpdates = startUpdates();
    const stopAuto = startAutoUpdate(navRef, ['Home', 'Exams', 'Study', 'Results', 'Me']);
    startProblemReports();
    return () => { stop(); stopUpdates(); stopAuto(); };
  }, [id]);
  useReminderRefresh();
  return null;
}

function Root() {
  const { ready, baseUrl, school, student, stale, locked } = useAuth();
  if (!ready) return <Loading page text="Starting…" />;
  if (stale) return <ReconnectScreen />;
  return (
    <>
      {student ? <SignedIn id={student.id} /> : null}
      {student && !locked ? <WarmWeb base={baseUrl} /> : null}
      <Routes baseUrl={baseUrl} school={school} student={student} />
      {/* A cover, not a new screen: what the student was doing (even a test) stays put underneath. */}
      {student && locked ? <View style={[StyleSheet.absoluteFill, { backgroundColor: C.bg }]}><PinLockScreen /></View> : null}
    </>
  );
}

function Routes({ baseUrl, school, student }: { baseUrl: string; school: any; student: any }) {
  return (
    <Stack.Navigator screenOptions={header}>
      {!baseUrl || !school ? (
        <Stack.Screen name="School" component={SchoolScreen} options={{ headerShown: false }} />
      ) : !student ? (
        <Stack.Screen name="Login" component={LoginScreen} options={{ headerShown: false }} />
      ) : (
        <>
          <Stack.Screen name="Main" component={MainTabs} options={{ headerShown: false }} />
          <Stack.Screen name="Report" component={ReportScreen} options={{ title: 'Report card' }} />
          <Stack.Screen name="MockWaecResult" component={MockWaecResultScreen} options={{ title: 'Competence result', headerRight: awake }} />
          <Stack.Screen name="Timetable" component={TimetableScreen} />
          <Stack.Screen name="Notices" component={NoticesScreen} />
          <Stack.Screen name="Updates" component={UpdatesScreen} options={{ title: 'Updates from school' }} />
          <Stack.Screen name="CbtSit" component={CbtSitScreen} options={{ title: 'Test', gestureEnabled: false }} />
          <Stack.Screen name="CbtResult" component={CbtResultScreen} options={{ title: 'Test result', headerRight: awake }} />
          <Stack.Screen name="MockSit" component={MockSitScreen} options={{ title: 'Mock JAMB', gestureEnabled: false }} />
          <Stack.Screen name="MockResult" component={MockResultScreen} options={{ title: 'Mock JAMB result', headerRight: awake }} />
          <Stack.Screen name="MockReview" component={MockReviewScreen} options={{ title: 'Answers', headerRight: awake }} />
          <Stack.Screen name="StudySubject" component={StudySubjectScreen} options={({ route }: any) => ({ title: route.params?.name || 'Subject' })} />
          <Stack.Screen name="Practice" component={PracticeScreen} options={({ route }: any) => ({ title: route.params?.title || 'Practice', headerRight: awake })} />
          <Stack.Screen name="Cards" component={CardsScreen} options={{ title: 'Flashcards' }} />
          <Stack.Screen name="Progress" component={ProgressScreen} options={{ title: 'Progress' }} />
          <Stack.Screen name="Calculator" component={CalculatorScreen} options={{ title: 'Calculator', presentation: 'modal' }} />
          <Stack.Screen name="PaperHome" component={PaperHomeScreen} options={{ title: 'Practice paper' }} />
          <Stack.Screen name="PaperSit" component={PaperSitScreen} options={{ title: 'Practice paper', gestureEnabled: false }} />
          <Stack.Screen name="PaperResult" component={PaperResultScreen} options={{ title: 'Paper result', headerRight: awake }} />
          <Stack.Screen name="RoundReview" component={RoundReviewScreen} options={{ title: 'Review', headerRight: awake }} />
          <Stack.Screen name="Novel" component={NovelScreen} options={{ title: 'The JAMB novel' }} />
          <Stack.Screen name="NovelChapter" component={NovelChapterScreen} options={{ title: 'Chapter', headerRight: awake }} />
          <Stack.Screen name="NovelMarks" component={NovelMarksScreen} options={{ title: 'My highlights' }} />
          <Stack.Screen name="NovelPeople" component={NovelPeopleScreen} options={{ title: "Who's who" }} />
          <Stack.Screen name="AdmissionTarget" component={AdmissionTargetScreen} options={{ title: 'Admission target' }} />
          <Stack.Screen name="NovelWords" component={NovelWordsScreen} options={{ title: 'My words' }} />
          <Stack.Screen name="TopicNotes" component={TopicNotesScreen} options={({ route }: any) => ({ title: route.params?.topic || 'Notes', headerRight: awake })} />
          <Stack.Screen name="Friends" component={FriendsScreen} options={{ title: 'Study friends' }} />
          <Stack.Screen name="Badges" component={BadgesScreen} options={{ title: 'Badges' }} />
          <Stack.Screen name="Sheet" component={SheetScreen} options={({ route }: any) => ({ title: `${route.params?.name || 'Formula'} sheet`, headerRight: awake })} />
          <Stack.Screen name="TopicSteps" component={TopicStepsScreen} options={({ route }: any) => ({ title: `${route.params?.topic || 'Topic'} in steps`, headerRight: awake })} />
          <Stack.Screen name="TopicStep" component={TopicStepScreen} options={({ route }: any) => ({ title: route.params?.step?.key === route.params?.finalKey ? (route.params?.step?.title || 'Step') : `Step ${route.params?.step?.num || ''}`, headerRight: awake })} />
          <Stack.Screen name="MyReports" component={MyReportsScreen} options={{ title: 'Questions you reported' }} />
          <Stack.Screen name="Revise" component={ReviseScreen} options={{ title: 'Due for revision', headerRight: awake }} />
          <Stack.Screen name="Repeats" component={RepeatsScreen} options={({ route }: any) => ({ title: 'Repeated · ' + (route.params?.name || ''), headerRight: awake })} />
          <Stack.Screen name="Plan" component={PlanScreen} options={{ title: 'Study plan' }} />
          <Stack.Screen name="Leaderboard" component={LeaderboardScreen} options={{ title: 'Class leaderboard' }} />
          <Stack.Screen name="Challenges" component={ChallengesScreen} options={{ title: 'Challenges' }} />
          <Stack.Screen name="Challenge" component={ChallengeScreen} options={{ title: 'Challenge', headerRight: awake }} />
          <Stack.Screen name="Sprint" component={SprintScreen} options={{ title: 'English sprint', headerRight: awake }} />
          <Stack.Screen name="Offline" component={OfflineStudyScreen} options={{ title: 'Study with no data' }} />
          <Stack.Screen name="OfflineSubject" component={OfflineSubjectScreen} options={({ route }: any) => ({ title: route.params?.name || 'Subject', headerRight: awake })} />
        </>
      )}
    </Stack.Navigator>
  );
}

/** Shows what went wrong instead of letting the app close, so a student can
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
          <Text style={{ color: tfg('#fff'), fontWeight: '700' }}>Try again</Text>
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
      <AuthProvider>
        <NavigationContainer theme={theme} ref={navRef} onReady={() => setScreen(navRef.getCurrentRoute()?.name)} onStateChange={() => setScreen(navRef.getCurrentRoute()?.name)}>
          <StatusBar style={DARK ? 'light' : 'dark'} />
          <Root />
        </NavigationContainer>
        <UpdatingCover />
      </AuthProvider>
    </SafeAreaProvider>
    </ErrorBoundary>
  );
}
