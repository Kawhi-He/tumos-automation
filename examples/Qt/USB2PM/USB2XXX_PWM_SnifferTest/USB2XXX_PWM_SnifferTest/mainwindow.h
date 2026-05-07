#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include <QMainWindow>
#include "usb2pwm.h"
#include "usb_device.h"
#include <QDebug>
#include <QMessageBox>

QT_BEGIN_NAMESPACE
namespace Ui { class MainWindow; }
QT_END_NAMESPACE

class MainWindow : public QMainWindow
{
    Q_OBJECT

public:
    MainWindow(QWidget *parent = nullptr);
    ~MainWindow();

    void PWMSnifferChannelnum();

private slots:
    void on_pushButtonSnifferPWM_clicked(bool checked);

private:
    Ui::MainWindow *ui;

    int DevHandle[20];
    int LIN_ChNum[20];
    int GetMsgTimer;

    // QObject interface
protected:
    void timerEvent(QTimerEvent *event);
};
#endif // MAINWINDOW_H
