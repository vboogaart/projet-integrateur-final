import { FileStatus } from "./file-status";

export interface FileData {
  id: string;
  author: string;
  name: string;
  uploadedDate: string;
  size: number;
  status: FileStatus;
  completion: number;
}

export interface FileMetadata {
  id: string;
  author: string;
  filename: string;
  date_upload: string;
  file_size: number;
  status: string;
  completion: number
}