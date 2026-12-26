// Minimal Qt6 Desktop Starter (Windows / macOS / Linux)
// Demonstrates the #1 GUI rule: NEVER block the UI thread!
// Run heavy work in a background thread and marshal UI updates via invokeMethod.
//
// Build standalone (after installing Qt6):
//   macOS:   brew install qt && cmake -S . -B build -DCMAKE_PREFIX_PATH=$(brew --prefix qt)
//   Linux:   sudo apt install qt6-base-dev && cmake -S . -B build
//   Windows: install Qt6 via Qt Online Installer or vcpkg, pass -DCMAKE_PREFIX_PATH=<qt_dir>

#include <QApplication>
#include <QLabel>
#include <QMetaObject>
#include <QPointer>
#include <QPushButton>
#include <QVBoxLayout>
#include <QWidget>

#include <chrono>
#include <thread>

int main(int argc, char* argv[]) {
    QApplication app(argc, argv);

    QWidget window;
    window.setWindowTitle("C++ Qt6 Worker Starter");
    window.resize(360, 160);

    auto* layout = new QVBoxLayout(&window);
    auto* status = new QLabel("Ready. Click the button to run a background task.", &window);
    auto* button = new QPushButton("Run 2s Task (No Freeze!)", &window);
    layout->addWidget(status);
    layout->addWidget(button);

    // Use QPointer so the worker safely skips updating if the user closed the window early
    QPointer<QLabel> safe_status = status;
    QPointer<QPushButton> safe_button = button;
    QPointer<QWidget> safe_window = &window;
    std::thread worker;

    QObject::connect(button, &QPushButton::clicked, &window,
                     [safe_status, safe_button, safe_window, &worker]() {
        if (worker.joinable()) worker.join();
        if (safe_button) safe_button->setEnabled(false);
        if (safe_status) safe_status->setText("Working on background thread...");

        worker = std::thread([safe_status, safe_button, safe_window]() {
            std::this_thread::sleep_for(std::chrono::seconds(2));
            if (!safe_window) return;
            QMetaObject::invokeMethod(
                safe_window,
                [safe_status, safe_button]() {
                    if (safe_status) safe_status->setText("Done! UI stayed responsive.");
                    if (safe_button) safe_button->setEnabled(true);
                },
                Qt::QueuedConnection);
        });
    });

    window.show();
    const int rc = app.exec();
    if (worker.joinable()) worker.join();
    return rc;
}
