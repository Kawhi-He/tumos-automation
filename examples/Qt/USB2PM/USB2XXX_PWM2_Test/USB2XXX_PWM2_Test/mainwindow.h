#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include <QMainWindow>
#include "usb_device.h"
#include "usb2pwm.h"
#include <QDebug>
#include <QMessageBox>
#include "usb2lin_ex.h"

QT_BEGIN_NAMESPACE
namespace Ui { class MainWindow; }
QT_END_NAMESPACE

class MainWindow : public QMainWindow
{
    Q_OBJECT

public:
    MainWindow(QWidget *parent = nullptr);
    ~MainWindow();

    void PWMOutputChannelnum();

private slots:
    void on_spinBoxOutputFreq_valueChanged(int arg1);

    void on_horizontalSliderOutputFreq_valueChanged(int value);

    void on_spinBoxDuty_valueChanged(int arg1);

    void on_horizontalSliderDuty_valueChanged(int value);

    void on_pushButtonOutputPWM_clicked(bool checked);

    void on_comboBoxPolarity_currentIndexChanged(int index);

private:
    Ui::MainWindow *ui;
    int DevHandle[20];
    int LIN_ChNum[20];
};
#endif // MAINWINDOW_H
