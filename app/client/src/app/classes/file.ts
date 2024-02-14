import { FileStatus } from "./file-status";

export interface File {
  name: string;
  uploadedDate: Date;
  size: number;
  status: FileStatus;
}
