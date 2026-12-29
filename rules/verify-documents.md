# Documents, pictures and exports: open them

Programs report success and lose half of the content. Seen by us: a browser printed a PDF without whole sections; ignored the landscape flag without `@page { size: landscape }`; took the picture before the scripts of the page had finished; put squares in place of letters; cut long tables at the edge; dropped every background without `print-color-adjust: exact`.

**PDF**
1. Take the text out (`pdftotext`) and compare: every heading of the source is there, in order, the first and the last paragraph too.
2. Number of pages against what was expected. File size: 5 KB or 50 MB for ten pages is a fault.
3. Turn the pages into pictures and look at them: letters of every language, tables, breaks, empty pages.

**Page**: open it, look at it narrow and wide, no failed files in the console.
**Picture**: size, no garbled words, nothing cut, and no author, place or device in its metadata if it goes out.
**Table or data**: number of rows against the source, first, middle and last row, sums computed again, numbers are numbers, dates did not swap day and month.
**Slides**: every slide as a picture; text that runs out of its box is the usual fault.

A check compares with the source. Reading only the result shows that it is pretty, not that it is whole.
