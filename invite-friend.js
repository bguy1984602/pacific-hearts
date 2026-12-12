// Invitations contain only member-edited text and the public homepage URL.
(() => {
  'use strict';
  const homepage = 'https://pacificheartsdating.com/';
  const get = id => document.getElementById(id);
  const dialog = get('inviteDialog');
  const message = get('inviteMessage');
  const link = get('inviteLink');
  const status = get('inviteStatus');
  const share = get('shareInvite');
  const copy = get('copyInviteLink');
  get('inviteFriend').addEventListener('click', () => {
    status.textContent = '';
    share.hidden = typeof navigator.share !== 'function';
    link.value = homepage;
    dialog.showModal();
  });
  get('closeInvite').addEventListener('click', () => dialog.close());
  copy.addEventListener('click', async () => {
    try {
      if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(homepage);
      status.textContent = 'Homepage link copied. Paste it wherever you choose.';
    } catch {
      link.focus();
      link.select();
      status.textContent = 'Select and copy the homepage link above using your device’s copy command.';
    }
  });
  share.addEventListener('click', async () => {
    share.disabled = true;
    status.textContent = '';
    try {
      await navigator.share({ title: 'Pacific Hearts', text: message.value.trim(), url: homepage });
      status.textContent = 'Share sheet closed.';
    } catch (error) {
      status.textContent = error?.name === 'AbortError'
        ? 'Sharing canceled. Nothing was sent by Pacific Hearts.'
        : 'Sharing is unavailable here. Use Copy link instead.';
    } finally {
      share.disabled = false;
    }
  });
  // Close an open invitation if the existing member area is hidden on sign-out.
  new MutationObserver(() => {
    if (get('memberBox').classList.contains('hidden') && dialog.open) dialog.close();
  }).observe(get('memberBox'), { attributes: true, attributeFilter: ['class'] });
})();
