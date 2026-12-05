import { createServer } from 'node:http';

const server = createServer((request, response) => response.end('tiny'));
server.listen(Number(process.env.PORT ?? 0), '127.0.0.1', () => console.log(`listening on http://127.0.0.1:${server.address().port}/`));
