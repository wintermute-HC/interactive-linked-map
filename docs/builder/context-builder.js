"use strict";

const ContextBuilder = (() => {
  const analysisFormats = new Set(["ilm-context-map-draft/1", "ilm-context-analysis/1"]);
  const functions = new Set(["transition", "response", "qualification", "contrast", "reprise"]);
  const modes = new Set(["explicit", "inferred"]);

  function matches(data) {
    return analysisFormats.has(data?.context_analysis?.format);
  }

  function validate(data, manuscript, normalize, ja, sourceUnits) {
    const errors = [];
    const fail = (where, en, jp, quote) => errors.push({where, msg: ja ? jp : en, quote});
    const lines = manuscript.replace(/\r\n?/g, "\n").split("\n");
    const nodes = new Map(data.nodes.map(node => [String(node.id), node]));
    const pair = (a, b) => JSON.stringify([String(a), String(b)].sort());
    const edges = new Set(data.links.map(link => pair(link.from, link.to)));
    for (const entry of data.analysis?.base ?? []) {
      if (!Array.isArray(entry) || entry.length !== 2 || !edges.has(pair(...entry))) {
        fail("analysis.base", "A Step 1 entry does not point to an existing link.", "手順1の記録に、存在しない線があります。");
      }
    }

    function locate(q) {
      if (!q || typeof q.text !== "string" || !normalize(q.text).length) return false;
      const a = q.first_line, b = q.last_line;
      return Number.isInteger(a) && Number.isInteger(b) && a >= 1 && b >= a &&
        b <= lines.length && normalize(lines.slice(a - 1, b).join("\n")).includes(normalize(q.text));
    }

    function belongs(q, id) {
      return nodes.get(id)?.quotes?.some(anchor => normalize(anchor.text) === normalize(q.text));
    }

    function offset(q) {
      const before = normalize(lines.slice(0, q.first_line - 1).join("\n")).length;
      return before + normalize(lines.slice(q.first_line - 1, q.last_line).join("\n")).indexOf(normalize(q.text));
    }

    for (const link of data.links) {
      const flow = link.reading_flow;
      if (flow == null) continue;
      const where = `${link.from} — ${link.to}`;
      const direction = flow.direction;
      if (!Array.isArray(direction) || direction.length !== 2 ||
          pair(...direction) !== pair(link.from, link.to) || !functions.has(flow.function) ||
          !modes.has(flow.support) || typeof flow.why !== "string" || !flow.why.trim()) {
        fail(where, "Check the reading direction, role, support, and explanation.", "読解の向き・役割・根拠の種別・説明を確認してください。");
        continue;
      }
      const quotes = flow.quotes;
      if (!Array.isArray(quotes) || quotes.length < 2 || !quotes.every(locate)) {
        fail(where, "Every reading quotation must match its indicated manuscript lines.", "読解の引用と原稿行が一致する必要があります。");
        continue;
      }
      /* As in analysis/ilm_reading_flow_20261209.py: the passages are different sentences with words,
         and each one is found in exactly one place of the manuscript. */
      const flat = normalize(manuscript);
      const keys = quotes.map(q => normalize(q.text).replace(/^[ .,:;!?。！？、]+|[ .,:;!?。！？、]+$/g, ""));
      if (new Set(keys).size !== keys.length || !quotes.every(q => { const v = String(q.text).normalize("NFKC").trim();
            return /\p{L}/u.test(v) && !/^(?:proof|(?:theorem|lemma|proposition)\s+\d+(?:\.\d+)*)[.:]?$/i.test(v); })) {
        fail(where, "The reading quotations must be different sentences with words.", "読解の引用は、言葉を含む別々の文でなければなりません。");
        continue;
      }
      const unitKeys = (sourceUnits || []).map(u => normalize(u.text));
      const place = q => { const k = normalize(q.text);
        const same = unitKeys.filter(u => u === k).length;
        return same || unitKeys.filter(u => u.includes(k)).length; };
      if (quotes.some(q => unitKeys.length ? place(q) !== 1 :
          (k => flat.indexOf(k) !== flat.lastIndexOf(k))(normalize(q.text)))) {
        fail(where, "A reading quotation appears in more than one place in the manuscript. Extend it so that it points to one place.", "読解の引用が原稿の複数の箇所にあります。1か所に決まるよう、引用を長くしてください。");
        continue;
      }
      if (unitKeys.length) {
        /* As in Python: the passages follow one another in different, increasing units of the manuscript. */
        const unitOf = q => { const k = normalize(q.text); const i = unitKeys.indexOf(k); return i >= 0 ? i : unitKeys.findIndex(u => u.includes(k)); };
        const order = quotes.map(unitOf);
        if (order.some((u, i) => i > 0 && u <= order[i - 1])) {
          fail(where, "The reading quotations must come from different sentences in manuscript order.", "読解の引用は、原稿の順に並んだ別々の文でなければなりません。");
          continue;
        }
      }
      const last = quotes.length - 1;
      const positions = quotes.map(offset);
      if (!belongs(quotes[0], String(direction[0])) || !belongs(quotes[last], String(direction[1])) ||
          positions.some((position, i) => i > 0 && position <= positions[i - 1])) {
        fail(where, "The endpoint quotations must belong to their concepts and follow manuscript order.", "両端の引用は対応する概念の文であり、引用は原稿順でなければなりません。");
      }
      if (flow.support === "explicit") {
        const cue = flow.cue;
        if (!locate(cue) || quotes.filter(q => q.first_line <= cue.first_line &&
            q.last_line >= cue.last_line && normalize(q.text).includes(normalize(cue.text))).length !== 1) {
          fail(where, "An explicit connection needs a cue in exactly one of the cited passages.", "明示的な接続には、引用した文の一つに特定できる接続語句が必要です。");
        }
      }
    }
    return errors;
  }

  function applyData(template, data) {
    const opening = "/*MAP_DATA_BEGIN*/";
    const closing = "/*MAP_DATA_END*/";
    const a = template.indexOf(opening) + opening.length;
    const b = template.indexOf(closing);
    if (a < opening.length || b <= a) throw new Error("Missing map data block");
    const json = JSON.stringify(data).replace(/</g, "\\u003c").replace(/\u2028/g, "\\u2028").replace(/\u2029/g, "\\u2029");
    return template.slice(0, a) + json + template.slice(b);
  }

  const crcTable = Uint32Array.from({length: 256}, (_, n) => {
    for (let i = 0; i < 8; i++) n = (n >>> 1) ^ ((n & 1) ? 0xedb88320 : 0);
    return n >>> 0;
  });

  function crc32(bytes) {
    let n = 0xffffffff;
    for (const value of bytes) n = (n >>> 8) ^ crcTable[(n ^ value) & 0xff];
    return (n ^ 0xffffffff) >>> 0;
  }

  function zip(entries) {
    const encoder = new TextEncoder();
    const files = [], central = [];
    let offset = 0, centralLength = 0;
    for (const [name, text] of entries) {
      const filename = encoder.encode(name), content = encoder.encode(text), crc = crc32(content);
      const header = new DataView(new ArrayBuffer(30));
      const directory = new DataView(new ArrayBuffer(46));
      header.setUint32(0, 0x04034b50, true);
      directory.setUint32(0, 0x02014b50, true);
      directory.setUint16(4, 20, true);
      for (const [view, delta] of [[header, 0], [directory, 2]]) {
        view.setUint16(4 + delta, 20, true);
        view.setUint16(12 + delta, 0x21, true);
        view.setUint32(14 + delta, crc, true);
        view.setUint32(18 + delta, content.length, true);
        view.setUint32(22 + delta, content.length, true);
        view.setUint16(26 + delta, filename.length, true);
      }
      directory.setUint32(42, offset, true);
      files.push(header.buffer, filename, content);
      central.push(directory.buffer, filename);
      offset += 30 + filename.length + content.length;
      centralLength += 46 + filename.length;
    }
    const end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true);
    end.setUint16(8, entries.length, true);
    end.setUint16(10, entries.length, true);
    end.setUint32(12, centralLength, true);
    end.setUint32(16, offset, true);
    return new Blob([...files, ...central, end.buffer], {type: "application/zip"});
  }

  function build(data) {
    const count = data.links.filter(link => link.reading_flow).length;
    const viewData = {
      ...data,
      context_analysis: {
        ...data.context_analysis,
        source_units: data.context_analysis.format === "ilm-context-analysis/1" &&
          Number.isInteger(data.context_analysis.source_units) ? data.context_analysis.source_units : null,
        reviewed_connections: count,
      },
    };
    return zip(Object.entries(CONTEXT_TEMPLATES).map(([name, source]) => [name, applyData(source, viewData)]));
  }

  return {matches, validate, build};
})();
