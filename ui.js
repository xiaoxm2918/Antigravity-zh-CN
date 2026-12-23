// Appended to the Hub preload. The installer embeds the local JSON dictionary.
;(() => {
  'use strict';
  if (window.top !== window || (location.protocol !== 'https:' && location.protocol !== 'http:') ||
      location.hostname !== '127.0.0.1' || !location.port) return;

  const dictionary = __ANTIGRAVITY_DICTIONARY_JSON__;
  const attributes = ['title', 'aria-label', 'placeholder'];
  const testIds = names => names.trim().split(/\s+/).map(id => `[data-testid="${id}"]`);
  // These regions can contain arbitrary text, including names identical to UI labels.
  const privateContent = [
    'script', 'style', 'template', 'noscript', 'svg', 'kbd', 'pre', 'code', 'iframe', 'webview',
    '[translate="no"]', '[contenteditable]:not([contenteditable="false"])',
    '[data-lexical-editor]', '[data-quotable="true"]', '[data-markdown-root]', '[data-turn-content]',
    '[data-session-message-id]', '[data-sidebar-row-id]', '[data-sidebar-row-folder-id]',
    '[data-project-name]', '[data-project-label]', '[data-project-card]', '[data-worktree-name]',
    '[data-member-name]', '[data-card-name]', '[data-file-uri]', '[data-variable-name]',
    '[data-symbol-name]', '[role="treeitem"]', '[role="log"]', '.monaco-editor', '.cm-editor',
    '.xterm', '.ProseMirror', '.material-symbols-outlined', '.material-icons',
    '[data-chat-mention-menu]', '[data-mention-menu]',
    '[data-testid^="github-repo-option-"]', '[data-testid^="gcp-project-combobox-option-"]',
    '[data-testid^="terminal-cwd-"]',
    ...testIds(`agent-response agent-message-bubble user-message user-message-bubble user-message-content
      teammate-message-bubble session-message-quote-block session-live-thinking-body session-reaction-reactor-row
      automation-name automation-instructions automation-last-run-error
      conversation-navigator file-title-name doc-row-title session-ref-title
      plugin-sidebar-sortable-item plugin-suggested-prompt-list plugin-suggested-prompt-row
      project-selector-trigger project-selector-item project-selector-list
      model-selector-item model-selector-custom-item
      artifact-view terminal-surface terminal-tab-surface browser-url-display
      branch-option branch-pill-label settings-app-version-details settings-error-messages-card
      settings-nav-item-Account ask-question-option ask-question-header-text
      coordinator-name-input sidebar-agent-hover-card-title webview-prompt-message
      ssh-host-label ssh-connect-host-option ssh-config-file-name voice-settings-mic
      webview-device-chooser-option rc-pairing-code permission-upload-file-path
      permission-upload-file-label computer-app-policy-path computer-app-policy-signer
      configure-branches-folder-label`)
  ].join(',');

  // Known first-party controls, settings surfaces, dialogs, menus, and dropdown popups.
  // User content, editors, and dynamic workspace/model/project items are excluded by privateContent above.
  const mainSection = '[data-testid="section-header"][data-section-id="main-section-header"]';
  const chrome = [
    mainSection, 'button[data-tooltip-id][aria-label="New Conversation"]',
    '.entrance-title', '.entrance-body', '.onboarding-shell',
    '.max-w-2xl.mx-auto', '.agy-card', '.agy-select-trigger', '.agy-overlay', '.agy-callout', '.agy-tip-card',
    '[data-select-popup]', '[data-popover-popup]', '[data-agy-overlay]',
    '[data-modal-shell]', '[data-bottom-sheet-popup]',
    '[role="dialog"]', '[role="alertdialog"]', '[role="menu"]', '[role="listbox"]',
    '[role="option"]', '[role="menuitem"]', '[role="menuitemcheckbox"]', '[role="menuitemradio"]',
    '[role="tooltip"]', '[role="tablist"]', '[role="tab"]',
    '[data-testid^="settings-nav-item-"]', '[data-testid^="onboarding-"]',
    '[data-testid^="cancel-delete-"]', '[data-testid^="confirm-delete-"]',
    '[data-testid^="palette-filter-"]', '[data-testid^="palette-sort-"]',
    '[data-testid^="title-menu-bar-"]', '[data-testid^="permissions-preset-option-"]',
    '[data-testid^="computer-permissions-"]', '[data-testid^="shortcut-row-"]',
    '[data-testid^="mode-option-"]', '[data-testid^="display-option-"]',
    '[data-testid^="scheme-option-"]', '[data-testid^="customize-"]',
    '[data-testid^="filter-"]', '[data-testid^="sort-option-"]', '[data-testid^="view-option-"]',
    '[data-testid^="marketplace-category-option-"]', '[data-testid^="plugins-tab-"]',
    '[data-testid^="voice-settings-"]', '[data-testid^="labs-switch-"]',
    '[data-testid^="trigger-"]', '[data-testid^="credential-"]', '[data-testid^="automation-kind-"]',
    ...testIds(`app-logo-menu app-logo-menu-file-submenu app-logo-menu-zoom-submenu app-update-button
      settings-button new-conversation-button app-icon-new-conversation-button extension-new-conversation
      sidebar-search-button toggle-maximize-pane cloud-trigger-detail-edit-in-chat cloud-trigger-detail-run-now
      composer-connectors-browse composer-connectors-manage remote-automation-chat-setup session-copy-thread-link
      sidebar-add-project-button automations-button plugins-button feeds-button sidebar-wsl-label
      sidebar-agents-show-item customize-sidebar-button customize-sidebar-menu
      settings-sidebar settings-disabled-notice settings-row-badge settings-search-empty settings-search-results
      settings-upload-debug-bundle-button settings-app-version-copy settings-error-messages-copy-button
      settings-app-version-card settings-app-version-caption tool-permissions-row telemetry-setting-row
      post-onboarding-welcome-modal post-onboarding-terms-body post-onboarding-welcome-tip
      model-selector-header model-selector-effort-header model-selector-effort-info
      model-selector-add-custom-model model-selector-empty model-selector-loading model-selector-refresh
      model-selector-upgrade-for-access model-selector-view-usage model-selector-effort-option
      plugins-section-header plugins-nav-more-button plugins-create-with-prompt plugins-submenu-empty plugins-tabs
      plugin-detail-added-badge plugin-permissions-allowed plugin-permissions-included plugin-sidecar-modal
      permissions-advanced-toggle permissions-default-tag permissions-use-global-settings
      project-selector-new-workspace project-selector-new-remote-project project-selector-configure-github-app
      project-selector-connect-github project-selector-connect-ssh-host project-add-folder-button
      project-folder-selection-next new-agent-personal-option new-agent-team-option new-sidecar-submit
      new-sidecar-back new-sidecar-no-project new-sidecar-modal sidecar-logs-modal
      automation-detail-page automation-settings automation-schedule-editor
      automation-settings-cancel automation-settings-save automation-run-now
      add-mcp-screen add-mcp-button add-resource-menu workspace-customizations-view
      ssh-connect-dialog voice-delete-recordings-modal toast-notification running-selection-bar
      side-panel-new-tab-view standalone-terminal-view terminal-password-warning
      sort-by-submenu-trigger sort-folders-submenu-trigger
      agent-selector-submenu agent-selector-option agent-selector-label
      load-older-messages-button file-tree-filter-empty empty-file-open-button
      bottom-terminal-panel-empty bottom-terminal-panel-empty-new bottom-terminal-panel-menu-kill
      bottom-terminal-panel-menu-split bottom-terminal-panel-title builtin-browser-back builtin-browser-forward
      builtin-browser-reload browser-clear-data-confirm browser-clear-data-cancel browser-clear-data-button
      browser-error-retry-button browser-error-open-external-button webview-downloads-empty
      settings-search-input new-tab-search-input project-selector-search file-tree-filter-input
      rename-conversation-input sidebar-navigation-items title-menu-bar home-greeting
      advanced-settings-notice settings-import-section settings-title-bar-text settings-account-refresh-button
      home-migrate-card customizations-add-button customizations-add-menu customizations-environment-menu
      customizations-environment-switcher customizations-loading-state customizations-offline-state
      live-browser-point-to-prompt-notice markdown-table-modal model-selector-edit-custom-model
      model-selector-header-refresh permission-mcp-server-header permission-tool-summary
      plugin-hooks-caution-list post-onboarding-terms-continue queued-messages-title select-plan-refresh
      upload-limit-modal-dismiss upload-limit-modal-drive-cta fg-stage-exit-split-button
      file-viewer-reconnecting-banner add-custom-mcp-server-button chat-automation-card
      computer-browser-use-prompt configure-branches-dialog configure-branches-trigger
      context-usage-popover custom-mcp-server-form customization-needs-review-badge
      dictation-native-audio-prompt dictation-settings-native-audio environment-selector-menu
      environment-selector-trigger file-tree-paused-notice inline-card-recommended-badge
      mcp-elicitation-decline-button mcp-elicitation-submit-button media-modal-side-panel
      media-zoom-controls plugin-auto-updates-row plugin-card-update-button plugin-detail-update-button
      plugin-updates-popover plugin-updates-trigger rc-pairing-modal rc-settings-pair-device-row
      rc-status-pill rc-status-popover read-file-media-inline-resume revert-prefork-note
      webview-picked-element-actions add-marketplace-advanced add-marketplace-error
      add-marketplace-fetch add-marketplace-preview add-marketplace-submit auto-locale-butter-bar
      chat-composer-queue-message chat-composer-split-send confirm-archive-conversation
      holiday-hat-card inline-audio-player inline-video-player instance-selector-paired-devices
      local-machine-bridge-settings-row manage-marketplace-row-default manage-marketplaces-done
      manage-marketplaces-retry marketplace-switcher marketplace-switcher-add
      marketplace-switcher-manage marketplace-switcher-menu marketplace-unsynced
      pdf-viewer-load-error pdf-viewer-loading pdf-viewer-retry response-language-section
      running-action-bar running-selection-clear running-stop-all settings-fullscreen-breadcrumbs
      settings-import-cancel settings-import-chat-info settings-import-done
      settings-import-tools-expand settings-memory-manage-button settings-memory-manage-row
      settings-memory-toggle-row sidebar-notification-badge-color-setting-row`)
  ].join(',');

  // These exact captions also occur on ordinary, unlabelled primary/secondary buttons.
  // Limit them to app-owned dialogs and menus rather than arbitrary workspace surfaces.
  const standardActions = new Set(['OK', 'Cancel', 'Save', 'Close', 'Back', 'Next', 'Continue',
    'Done', 'Apply', 'Retry', 'Confirm', 'Open Settings', 'Learn more', 'Sign in', 'Copy',
    'Paste', 'Cut', 'Settings', 'Delete', 'Remove', 'Rename', 'Archive', 'Unarchive']);
  const action = 'button,[role="button"],[role="menuitem"],[role="menuitemcheckbox"]';
  const dialog = '[role="dialog"],[role="alertdialog"],[role="menu"]';
  function translated(value, element, attribute) {
    if (!value || value.length > 8192) return;
    const key = value.trim();
    if (!Object.hasOwn(dictionary, key)) return;
    const localized = dictionary[key];
    if (typeof localized !== 'string' || !localized || localized === key) return;
    // The virtualized sidebar mixes application headings with arbitrary user names.
    if (element.closest('[data-testid="conversation-list-sidebar"]') && !element.closest(mainSection)) return;
    const isChrome = element.closest(chrome) ||
      (standardActions.has(key) && element.closest(action) && element.closest(dialog));
    // A placeholder describes an input. Never inspect its current value or text children.
    const isHint = attribute === 'placeholder' && element.matches('input,textarea');
    if ((!isChrome && !isHint) || element.closest(privateContent)) return;
    const start = value.indexOf(key);
    return value.slice(0, start) + localized + value.slice(start + key.length);
  }

  function visit(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      const parent = node.parentElement;
      if (!parent || parent.matches('textarea')) return;
      const text = translated(node.data, parent);
      if (text !== undefined) node.data = text;
    } else if (node.nodeType === Node.ELEMENT_NODE) {
      for (const attribute of attributes) {
        const text = translated(node.getAttribute(attribute), node, attribute);
        if (text !== undefined) node.setAttribute(attribute, text);
      }
    }
  }

  function start() {
    const roots = new Set();
    let cursor = null;
    let timer;
    const filter = {acceptNode(node) {
      return node.nodeType === Node.ELEMENT_NODE && node.matches(privateContent)
        ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
    }};
    function flush() {
      timer = undefined;
      const deadline = performance.now() + 6;
      do {
        if (!cursor) {
          const first = roots.values().next();
          if (first.done) return;
          const node = first.value;
          roots.delete(node);
          const element = node.nodeType === Node.ELEMENT_NODE ? node : node.parentElement;
          if (!node.isConnected || !element || element.closest(privateContent)) continue;
          visit(node);
          if (node.nodeType === Node.ELEMENT_NODE) {
            cursor = document.createTreeWalker(node, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, filter);
          }
        } else {
          const node = cursor.nextNode();
          if (node && node.isConnected) visit(node);
          else cursor = null;
        }
      } while (performance.now() < deadline);
      if (roots.size || cursor) timer = setTimeout(flush, 0);
    }
    function schedule() {
      if (timer === undefined) timer = setTimeout(flush, 0);
    }
    new MutationObserver(records => {
      for (const change of records) {
        if (change.type === 'childList') {
          for (const node of change.addedNodes) roots.add(node);
        } else if (change.type === 'attributes') {
          // Only this attribute changed. Do not rescan all descendants.
          const el = change.target;
          const text = translated(el.getAttribute(change.attributeName), el, change.attributeName);
          if (text !== undefined) el.setAttribute(change.attributeName, text);
        } else {
          roots.add(change.target);
        }
      }
      if (roots.size) schedule();
    }).observe(document, {subtree:true, childList:true, characterData:true, attributes:true,
      attributeFilter:attributes});
    roots.add(document.documentElement);
    schedule();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, {once:true});
  else start();
})();
