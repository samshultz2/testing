import React from 'react';
import { Text } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { NavigationContainer, DefaultTheme } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { AuthProvider, useAuth } from './src/auth';
import { C, Loading } from './src/ui';
import SchoolScreen from './src/screens/SchoolScreen';
import LoginScreen from './src/screens/LoginScreen';
import HomeScreen from './src/screens/HomeScreen';
import ResultsScreen from './src/screens/ResultsScreen';
import ReportScreen from './src/screens/ReportScreen';
import TimetableScreen from './src/screens/TimetableScreen';
import NoticesScreen from './src/screens/NoticesScreen';
import MeScreen from './src/screens/MeScreen';
import ExamsScreen from './src/screens/ExamsScreen';
import CbtSitScreen from './src/screens/CbtSitScreen';
import CbtResultScreen from './src/screens/CbtResultScreen';
import MockSitScreen from './src/screens/MockSitScreen';
import MockResultScreen from './src/screens/MockResultScreen';
import MockReviewScreen from './src/screens/MockReviewScreen';
import StudyScreen from './src/screens/StudyScreen';
import StudySubjectScreen from './src/screens/StudySubjectScreen';
import PracticeScreen from './src/screens/PracticeScreen';
import CardsScreen from './src/screens/CardsScreen';
import ProgressScreen from './src/screens/ProgressScreen';
import CalculatorScreen from './src/screens/CalculatorScreen';

const Stack = createNativeStackNavigator();
const Tabs = createBottomTabNavigator();

const theme = { ...DefaultTheme, colors: { ...DefaultTheme.colors, primary: C.brand, background: C.bg } };
const header = { headerStyle: { backgroundColor: C.brand }, headerTintColor: '#fff', headerTitleStyle: { fontWeight: '700' as const } };
const icon = (glyph: string) => ({ color }: { color: string }) => <Text style={{ color, fontSize: 20 }}>{glyph}</Text>;

function MainTabs() {
  return (
    <Tabs.Navigator screenOptions={{ ...header, tabBarActiveTintColor: C.brand, tabBarLabelStyle: { fontSize: 12, fontWeight: '600' } }}>
      <Tabs.Screen name="Home" component={HomeScreen} options={{ tabBarIcon: icon('⌂'), title: 'Home' }} />
      <Tabs.Screen name="Exams" component={ExamsScreen} options={{ tabBarIcon: icon('✎'), title: 'Tests' }} />
      <Tabs.Screen name="Study" component={StudyScreen} options={{ tabBarIcon: icon('◆'), title: 'Study' }} />
      <Tabs.Screen name="Results" component={ResultsScreen} options={{ tabBarIcon: icon('★'), title: 'Results' }} />
      <Tabs.Screen name="Me" component={MeScreen} options={{ tabBarIcon: icon('☺'), title: 'Me' }} />
    </Tabs.Navigator>
  );
}

function Root() {
  const { ready, baseUrl, school, student } = useAuth();
  if (!ready) return <Loading text="Starting…" />;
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
          <Stack.Screen name="Timetable" component={TimetableScreen} />
          <Stack.Screen name="Notices" component={NoticesScreen} />
          <Stack.Screen name="CbtSit" component={CbtSitScreen} options={{ title: 'Test', gestureEnabled: false }} />
          <Stack.Screen name="CbtResult" component={CbtResultScreen} options={{ title: 'Test result' }} />
          <Stack.Screen name="MockSit" component={MockSitScreen} options={{ title: 'Mock JAMB', gestureEnabled: false }} />
          <Stack.Screen name="MockResult" component={MockResultScreen} options={{ title: 'Mock JAMB result' }} />
          <Stack.Screen name="MockReview" component={MockReviewScreen} options={{ title: 'Answers' }} />
          <Stack.Screen name="StudySubject" component={StudySubjectScreen} options={({ route }: any) => ({ title: route.params?.name || 'Subject' })} />
          <Stack.Screen name="Practice" component={PracticeScreen} options={({ route }: any) => ({ title: route.params?.title || 'Practice' })} />
          <Stack.Screen name="Cards" component={CardsScreen} options={{ title: 'Flashcards' }} />
          <Stack.Screen name="Progress" component={ProgressScreen} options={{ title: 'Progress' }} />
          <Stack.Screen name="Calculator" component={CalculatorScreen} options={{ title: 'Calculator', presentation: 'modal' }} />
        </>
      )}
    </Stack.Navigator>
  );
}

export default function App() {
  return (
    <SafeAreaProvider>
      <AuthProvider>
        <NavigationContainer theme={theme}>
          <StatusBar style="light" />
          <Root />
        </NavigationContainer>
      </AuthProvider>
    </SafeAreaProvider>
  );
}
