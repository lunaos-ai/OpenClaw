import type { SlackSendIdentity } from "./send.js";
import { sendMessageSlack, updateMessageSlack } from "./send.js";

const SLACK_DRAFT_MAX_CHARS = 4000;
const DEFAULT_THROTTLE_MS = 300;

export type SlackDraftStream = {
  update: (text: string) => void;
  flush: () => Promise<void>;
  stop: () => void;
};

export function createSlackDraftStream(params: {
  to: string;
  accountId: string;
  token?: string;
  threadTs?: string;
  identity?: SlackSendIdentity;
  maxChars?: number;
  throttleMs?: number;
  log?: (message: string) => void;
  warn?: (message: string) => void;
}): SlackDraftStream {
  const maxChars = Math.min(params.maxChars ?? SLACK_DRAFT_MAX_CHARS, SLACK_DRAFT_MAX_CHARS);
  const throttleMs = Math.max(50, params.throttleMs ?? DEFAULT_THROTTLE_MS);

  let lastSentText = "";
  let lastSentAt = 0;
  let pendingText = "";
  let inFlight = false;
  let timer: ReturnType<typeof setTimeout> | undefined;
  let stopped = false;
  let messageId: string | undefined;

  const sendDraft = async (text: string) => {
    if (stopped) {
      return;
    }
    const trimmed = text.trimEnd();
    if (!trimmed) {
      return;
    }
    if (trimmed.length > maxChars) {
      stopped = true;
      params.warn?.(`slack draft stream stopped (draft length ${trimmed.length} > ${maxChars})`);
      return;
    }
    if (trimmed === lastSentText) {
      return;
    }
    lastSentText = trimmed;
    lastSentAt = Date.now();

    const opts = {
      accountId: params.accountId,
      token: params.token,
      threadTs: params.threadTs,
      identity: params.identity,
    };

    try {
      if (!messageId) {
        const result = await sendMessageSlack(params.to, trimmed, opts);
        messageId = result.messageId;
      } else {
        await updateMessageSlack(params.to, messageId, trimmed, opts);
      }
    } catch (err) {
      stopped = true;
      params.warn?.(
        `slack draft stream failed: ${err instanceof Error ? err.message : String(err)}`,
      );
    }
  };

  const flush = async () => {
    if (timer) {
      clearTimeout(timer);
      timer = undefined;
    }
    if (inFlight) {
      schedule();
      return;
    }
    const text = pendingText;
    const trimmed = text.trim();
    if (!trimmed) {
      if (pendingText === text) {
        pendingText = "";
      }
      if (pendingText) {
        schedule();
      }
      return;
    }
    pendingText = "";
    inFlight = true;
    try {
      await sendDraft(text);
    } finally {
      inFlight = false;
    }
    if (pendingText) {
      schedule();
    }
  };

  const schedule = () => {
    if (timer) {
      return;
    }
    const delay = Math.max(0, throttleMs - (Date.now() - lastSentAt));
    timer = setTimeout(() => {
      void flush();
    }, delay);
  };

  const update = (text: string) => {
    if (stopped) {
      return;
    }
    pendingText = text;
    if (inFlight) {
      schedule();
      return;
    }
    if (!timer && Date.now() - lastSentAt >= throttleMs) {
      void flush();
      return;
    }
    schedule();
  };

  const stop = () => {
    stopped = true;
    pendingText = "";
    if (timer) {
      clearTimeout(timer);
      timer = undefined;
    }
  };

  return { update, flush, stop };
}
