// Leaving a screen with unsaved work asks first (back button, swipe, or the
// Android back key). `isDirty` is read at the moment of leaving.
import { useEffect, useRef } from 'react';
import { confirm } from './confirm';

export function useLeaveGuard(navigation: any, isDirty: () => boolean, what = 'changes') {
  const check = useRef(isDirty); check.current = isDirty;
  useEffect(() => navigation.addListener('beforeRemove', (e: any) => {
    if (!check.current()) return;
    e.preventDefault();
    confirm('Leave without saving?', `You have ${what} that are not saved yet.`, 'Leave').then((ok) => {
      if (ok) { check.current = () => false; navigation.dispatch(e.data.action); }
    });
  }), [navigation]); // eslint-disable-line react-hooks/exhaustive-deps
}
