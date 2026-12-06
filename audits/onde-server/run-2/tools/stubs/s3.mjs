import { record } from './record.mjs';
class Cmd { constructor(input) { this.input = input; this.name = this.constructor.name; } }
export class PutObjectCommand extends Cmd {}
export class GetObjectCommand extends Cmd {}
export class DeleteObjectCommand extends Cmd {}
export class ListObjectsV2Command extends Cmd {}
export class HeadObjectCommand extends Cmd {}
export class HeadBucketCommand extends Cmd {}
export class S3Client { constructor(c) {} async send(cmd) { const i = { ...cmd.input }; if (i.Body && typeof i.Body !== 'string') i.Body = `<${i.Body.length ?? '?'} bytes>`; record('s3', { cmd: cmd.name, input: i }); return { Contents: [] }; } }
