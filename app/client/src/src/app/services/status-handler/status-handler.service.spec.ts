import { TestBed } from '@angular/core/testing';

import { StatusHandlerService } from './status-handler.service';

describe('StatusHandlerService', () => {
  let service: StatusHandlerService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(StatusHandlerService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
