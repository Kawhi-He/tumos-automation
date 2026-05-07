#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include <QMainWindow>
#include "usb_device.h"
#include "usb2lin.h"
#include "usb2lin_ex.h"
#include <QMessageBox>
#include <QDebug>
#include <QDateTime>

QT_BEGIN_NAMESPACE
namespace Ui { class MainWindow; }
QT_END_NAMESPACE

class MainWindow : public QMainWindow
{
    Q_OBJECT

public:
    MainWindow(QWidget *parent = nullptr);
    ~MainWindow();

    void LINChannelNum();
    unsigned char LIN_CheckPID(unsigned char id);
private slots:
    void on_pushButtonInit_clicked();

    void on_pushButtonScanDev_clicked();

    void on_pushButtonClearRev_clicked();

    void on_pushButtonSend_clicked();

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
