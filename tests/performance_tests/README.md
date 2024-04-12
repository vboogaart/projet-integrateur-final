## Performance Testing with JMeter

This project uses Apache JMeter for performance testing. The JMeter test plan is located in [tests/performance_tests/upload_file_perf_test.jmx](tests/performance_tests/upload_file_perf_test.jmx).

### Running the tests

1. Open JMeter in this directory.
2. Select `File > Open` and navigate to the `upload_file_perf_test.jmx` file.
3. Modify the user-defined variables as needed. The current variables are:
   - `username`: The username for the system under test. ex: brainInnov
   - `password`: The password for the system under test. ex: test
   - `host`: The host of the system under test. ex: localhost:80
   - `file_to_upload`: The name of the file to upload for testing. ex: ../report_test
   - `file_ext`: The extension of the file to upload. ex: pdf
4. Run the test plan.
    4.1 Run Test upload doc test to generate at least one report and wait for it to have success status.
    4.2 Run Get Report and Comment test.
    4.3 Get Download preprocess

