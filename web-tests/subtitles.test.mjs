import assert from 'node:assert/strict';
import {timestamp,subtitles} from '../web/subtitles.mjs';
assert.equal(timestamp(3661.125), '01:01:01.125');
const rows=[{start:0,end:1.234,text:'Hello'},{start:1.234,end:4,text:'World'}];
assert.equal(subtitles(rows),'1\n00:00:00,000 --> 00:00:01,234\nHello\n\n2\n00:00:01,234 --> 00:00:04,000\nWorld\n');
assert.match(subtitles(rows,true),/^WEBVTT\n\n00:00:00.000 --> 00:00:01.234/);
console.log('Whisper Studio web tests passed');
