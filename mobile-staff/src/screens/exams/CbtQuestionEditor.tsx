import React, { useLayoutEffect, useRef, useState } from 'react';
import { ActivityIndicator, View } from 'react-native';
import { getBaseUrl, getToken, authHeaders } from '../../api';
import { postForm } from '../../site';
import { getWebView } from '../../webview';
import { Blank } from '../../kit';
import { Button, C, Text } from '../../ui';
import { DARK, tbg, tfg, tbd } from '../../theme';

const B = '/cbt';

/** Write or edit a CBT question in the website's own editor: the subject's
 *  symbol palette, formulas built visually, the student view drawn by
 *  MathJax, topic and sub-topic lists, and a figure. Saving goes through the
 *  website's add / edit question view. */
export function CbtQuestionEditorScreen({ navigation, route }: any) {
  const { examId, questionId, topic, subtopic, marks, bankSubjectId, mock } = route.params || {};
  const bank = bankSubjectId !== undefined;
  // mock: { subjectId, questionId?, section?, passageId?, examBody?, examYear? } — a Mock JAMB bank question
  const WebView = getWebView();
  const wv = useRef<any>(null);
  const [failed, setFailed] = useState('');
  const [key, setKey] = useState(0);
  const added = useRef(0);
  useLayoutEffect(() => { navigation.setOptions({ title: questionId || mock?.questionId ? 'Edit question' : bank || mock ? 'Add to the question bank' : 'Add a question' }); }, [navigation, questionId, bank, mock]);
  if (!WebView) return <Blank icon="construct-outline" title="Install the latest app" text="This version of the app can't show the maths editor. Install the newest EduSyncra Staff app to use it." />;
  const q = new URLSearchParams(mock ? (mock.questionId ? { mock_question_id: String(mock.questionId) }
    : { mock: '1', subject_id: String(mock.subjectId || ''), section: mock.section || '', passage_id: mock.passageId ? String(mock.passageId) : '', exam_body: mock.examBody || '', exam_year: mock.examYear || '', topic: topic || '' })
    : questionId ? { question_id: String(questionId) } : bank ? { bank: '1', subject_id: String(bankSubjectId || ''), topic: topic || '' } : { exam_id: String(examId), topic: topic || '', subtopic: subtopic || '', marks: marks || '' });
  if (DARK) q.set('theme', 'dark');   // the page then uses the app's dark colours
  const uri = `${getBaseUrl()}/api/v1/staff/cbt/question-editor?${q.toString()}`;
  const base = getBaseUrl();
  const call = (fn: string, ...a: any[]) => wv.current?.injectJavaScript(`window.${fn} && window.${fn}(${a.map((x) => JSON.stringify(x)).join(',')});true;`);
  const save = async (m: any) => {
    const url = mock ? (mock.questionId ? `/mock-jamb/bank/question/${mock.questionId}/edit` : '/mock-jamb/bank/question/add')
      : questionId ? `${B}/questions/${questionId}/edit` : bank ? `${B}/bank/add` : `${B}/exams/${examId}/questions/add`;
    const extra = mock && !mock.questionId ? { subject_id: mock.subjectId || '', ...(mock.passageId ? { passage_id: mock.passageId } : {}) } : bank ? { subject_id: bankSubjectId || '' } : {};
    const r = await postForm(url, { ...(m.fields || {}), ...extra }, m.image);
    if (!r.ok) return call('appFailed', r.error);
    if (questionId || mock?.questionId) { navigation.goBack(); return; }
    added.current += 1;
    call('appSaved', `${r.message || 'Question added.'} (${added.current} added) Write the next one, or go back when done.`, true);
  };
  // A picture for the explanation or model answer: uploaded here, its address
  // handed back to the page, which puts [img: …] into the text.
  const picture = async (m: any) => {
    const r = await postForm('/mock-jamb/bank/picture', {}, m.image);
    call('appPicture', m.req, r.ok ? r.url : null, r.ok ? '' : r.error);
  };
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#f1f5f9') }}>
      {failed ? (
        <Blank icon="cloud-offline-outline" title="Couldn't open the editor" text={failed}>
          <Button title="Try again" icon="refresh" onPress={() => { setFailed(''); setKey(key + 1); }} style={{ marginTop: 12 }} />
        </Blank>
      ) : (
        <WebView key={key} ref={wv} source={{ uri, headers: authHeaders() }}
          style={{ backgroundColor: DARK ? '#0b1220' : '#f1f5f9' }}
          originWhitelist={[base + '*']} javaScriptEnabled domStorageEnabled setSupportMultipleWindows={false}
          allowFileAccess={false} mediaPlaybackRequiresUserAction keyboardDisplayRequiresUserAction={false}
          startInLoadingState renderLoading={() => (
            <View style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg('#f1f5f9') }}>
              <ActivityIndicator color={C.brand} /><Text style={{ color: C.muted, marginTop: 8 }}>Opening the editor…</Text>
            </View>
          )}
          onShouldStartLoadWithRequest={(r: any) => r.url === uri || r.url.startsWith(base + '/static/') || r.url === 'about:blank' || r.url.startsWith('data:') || r.url.startsWith('blob:')}
          onHttpError={(e: any) => setFailed(e.nativeEvent.statusCode === 403 ? "You don't have permission to change this exam's questions." : `The school's website answered with an error (${e.nativeEvent.statusCode}).`)}
          onError={() => setFailed('Check your internet connection and try again.')}
          onMessage={(e: any) => { let m: any; try { m = JSON.parse(e.nativeEvent.data); } catch { return; } if (m.type === 'save') save(m); else if (m.type === 'picture') picture(m); }} />
      )}
    </View>
  );
}
