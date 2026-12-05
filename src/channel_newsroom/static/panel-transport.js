'use strict';

function readAccessToken() {
  const key = 'channel-newsroom-access';
  const access = new URLSearchParams(location.hash.slice(1)).get('access');
  if (access !== null) history.replaceState(null, '', location.pathname + location.search);
  try {
    if (access !== null) sessionStorage.setItem(key, access);
    return sessionStorage.getItem(key);
  } catch {
    // Storage may be disabled. Keep access for the current page only.
    return access;
  }
}

const accessToken = readAccessToken();
window.addEventListener('hashchange', () => {
  if (new URLSearchParams(location.hash.slice(1)).has('access')) location.reload();
});

async function desktopRequest(path, data, csrfToken) {
  if (!accessToken) throw new Error('forbidden');
  const headers = {'X-Panel-Token': accessToken};
  const options = {headers, mode: 'same-origin', redirect: 'error'};
  if (data !== undefined) {
    options.method = 'POST';
    options.body = JSON.stringify(data);
    headers['Content-Type'] = 'application/json';
    headers['X-CSRF-Token'] = csrfToken;
  }
  const response = await fetch(path, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error);
  return result;
}
