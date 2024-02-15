import { FileStatus } from "./file-status";

export interface File {
  id: number;
  author: string;
  name: string;
  uploadedDate: Date;
  size: number;
  status: FileStatus;
}
